import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

import data_manager as dm
import file_manager as fm
import image_handler as ih

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------------------------------------------------------------------------
# Style constants (one place to tweak the look of the whole app)
# ---------------------------------------------------------------------------
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 26, "bold")
FONT_SECTION = (FONT_FAMILY, 18, "bold")
FONT_LABEL = (FONT_FAMILY, 13)
FONT_SMALL = (FONT_FAMILY, 12)
FONT_PRICE = (FONT_FAMILY, 18, "bold")

SIDEBAR_COLOR = ("#EDEFF2", "#1F2228")
CARD_COLOR = ("#FFFFFF", "#2A2E35")
CARD_BORDER = ("#D9DCE1", "#3A3F47")
MUTED_TEXT = ("#5F6670", "#A0A6B0")
ACCENT = "#3B8ED0"

CARD_IMAGE_SIZE = (260, 160)  # every card photo is cropped to this size
POPUP_IMAGE_SIZE = (420, 300)  # max size of the photo in the details popup (whole photo, not cropped)
CARD_COLUMNS = 3
POSITIVE = ("#1E8E3E", "#5BC27A")  # green: cheaper than average
NEGATIVE = ("#C5221F", "#F28B82")  # red: more expensive than average
FAVORITE_COLOR = "#F4B400"         # gold star


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Real Estate & Property Explorer")
        self.geometry("1150x700")  # size used when the user "restores down" the window
        self.minsize(950, 600)
        # Open maximized (full screen, but still a normal window with title bar).
        # after(0, ...) waits until the window exists; otherwise CustomTkinter overrides it.
        self.after(0, self.maximize_window)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Data: loaded once at startup (README: Data Flow, step 1)
        self.df = self.load_properties()
        self.current_results = self.df  # listings currently shown (used by statistics and exports)
        self.current_filters = None     # filters of the last search (None = all listings), for the report
        self.favorites = fm.load_favorites()  # set of favorite IDs, saved in favorites.txt
        self.favorite_buttons = {}            # property ID -> star buttons showing it (card + popup)
        self.watermarks = fm.load_watermarks()  # property ID -> watermark text, saved in watermarks.json
        self.card_photos = {}  # property ID -> (card photo label, filename), to update watermarks
        self.image_cache = {}  # (filename, watermark) -> CTkImage, so photos are not re-read

        self.build_sidebar()
        self.build_main_area()

        # Show every listing when the app opens
        if self.df is not None:
            self.display_properties(self.df)

    def maximize_window(self):
        """Maximize the window: 'zoomed' works on Windows/macOS, '-zoomed' on Linux."""
        try:
            self.state("zoomed")
        except Exception:
            self.attributes("-zoomed", True)

    # -----------------------------------------------------------------------
    # Data loading
    # -----------------------------------------------------------------------
    def load_properties(self):
        """Load the CSV through data_manager; show a message box instead of crashing."""
        try:
            return dm.load_data()
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("Data error", str(error))
            return None

    # -----------------------------------------------------------------------
    # Layout
    # -----------------------------------------------------------------------
    def build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=SIDEBAR_COLOR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.pack_propagate(False)

        self.filters_label = ctk.CTkLabel(self.sidebar, text="Filters", font=FONT_SECTION)
        self.filters_label.pack(padx=20, pady=(24, 12), anchor="w")

        self.city_label = ctk.CTkLabel(self.sidebar, text="City", font=FONT_LABEL)
        self.city_label.pack(padx=20, pady=(8, 0), anchor="w")
        self.city_menu = ctk.CTkOptionMenu(self.sidebar, values=[dm.ALL_CITIES])
        self.city_menu.pack(padx=20, pady=(4, 10), fill="x")

        self.price_label = ctk.CTkLabel(self.sidebar, text="", font=FONT_LABEL)
        self.price_label.pack(padx=20, pady=(8, 0), anchor="w")
        self.price_slider = ctk.CTkSlider(self.sidebar, command=self.update_price_label)
        self.price_slider.pack(padx=20, pady=(4, 10), fill="x")
        self.refresh_filter_options()  # city list and slider range come from the dataset

        self.bedrooms_label = ctk.CTkLabel(self.sidebar, text="Minimum bedrooms", font=FONT_LABEL)
        self.bedrooms_label.pack(padx=20, pady=(8, 0), anchor="w")
        self.bedrooms_menu = ctk.CTkOptionMenu(self.sidebar, values=["Any", "1", "2", "3", "4", "5+"])
        self.bedrooms_menu.pack(padx=20, pady=(4, 10), fill="x")

        self.bathrooms_label = ctk.CTkLabel(self.sidebar, text="Minimum bathrooms", font=FONT_LABEL)
        self.bathrooms_label.pack(padx=20, pady=(8, 0), anchor="w")
        self.bathrooms_menu = ctk.CTkOptionMenu(self.sidebar, values=["Any", "1", "2", "3", "4", "5+"])
        self.bathrooms_menu.pack(padx=20, pady=(4, 10), fill="x")

        # Show only the properties marked with a star
        self.favorites_switch = ctk.CTkSwitch(self.sidebar, text="", font=FONT_LABEL)
        self.favorites_switch.pack(padx=20, pady=(10, 0), anchor="w")
        self.update_favorites_switch_label()

        self.search_button = ctk.CTkButton(self.sidebar, text="Search", height=36,
                                           font=(FONT_FAMILY, 14, "bold"),
                                           command=self.on_search_click)
        self.search_button.pack(padx=20, pady=(20, 8), fill="x")

        self.reset_button = ctk.CTkButton(self.sidebar, text="Reset filters", height=32,
                                          fg_color="transparent", border_width=1,
                                          text_color=("gray20", "gray85"),
                                          command=self.on_reset_click)
        self.reset_button.pack(padx=20, pady=(0, 20), fill="x")

        # Analytics & export: all of them work on the listings currently shown
        self.analytics_label = ctk.CTkLabel(self.sidebar, text="Analytics & Export", font=FONT_SECTION)
        self.analytics_label.pack(padx=20, pady=(12, 8), anchor="w")

        self.stats_button = ctk.CTkButton(self.sidebar, text="View statistics", height=32,
                                          command=self.show_overall_stats_popup)
        self.stats_button.pack(padx=20, pady=(0, 8), fill="x")

        self.report_button = ctk.CTkButton(self.sidebar, text="Generate Report", height=32,
                                           command=self.on_generate_report_click)
        self.report_button.pack(padx=20, pady=(0, 8), fill="x")

        self.export_button = ctk.CTkButton(self.sidebar, text="Export CSV", height=32,
                                           command=self.on_export_csv_click)
        self.export_button.pack(padx=20, pady=(0, 20), fill="x")

    def refresh_filter_options(self):
        """Fill the city list and the price-slider range from the loaded dataset."""
        if self.df is not None:
            cities = dm.get_cities(self.df)
            low = int(self.df["Price"].min() // 10000 * 10000)
            high = int(-(-self.df["Price"].max() // 10000) * 10000)
        else:
            cities, low, high = [dm.ALL_CITIES], 150000, 900000
        high = max(high, low + 10000)  # the slider needs two different ends

        self.city_menu.configure(values=cities)
        self.city_menu.set(dm.ALL_CITIES)
        self.price_slider.configure(from_=low, to=high, number_of_steps=(high - low) // 10000)
        self.price_slider.set(high)
        self.update_price_label(high)

    def build_main_area(self):
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(2, weight=1)

        self.title_label = ctk.CTkLabel(self.main_area, text="Find your next home", font=FONT_TITLE)
        self.title_label.grid(row=0, column=0, sticky="w")

        self.import_button = ctk.CTkButton(self.main_area, text="Import CSV", width=130, height=32,
                                           command=self.on_import_csv_click)
        self.import_button.grid(row=0, column=1, sticky="e")

        # One-line summary of the current results (README: Analytics)
        self.stats_label = ctk.CTkLabel(self.main_area, text="", font=FONT_LABEL,
                                        text_color=MUTED_TEXT)
        self.stats_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 12))

        # Scrollable area that holds the property cards
        self.results_frame = ctk.CTkScrollableFrame(self.main_area, fg_color="transparent")
        self.results_frame.grid(row=2, column=0, columnspan=2, sticky="nsew")
        for col in range(CARD_COLUMNS):
            self.results_frame.grid_columnconfigure(col, weight=1, uniform="cards")

    # -----------------------------------------------------------------------
    # Event handlers
    # -----------------------------------------------------------------------
    def update_price_label(self, value):
        self.price_label.configure(text=f"Max price: ${int(value):,}")

    def on_search_click(self):
        """Read the sidebar filters, ask data_manager for matches and show them as cards."""
        if self.df is None:
            messagebox.showerror("Data error", "No property data is loaded.")
            return

        city = self.city_menu.get()
        max_price = self.price_slider.get()
        min_bedrooms = self.menu_to_number(self.bedrooms_menu.get())
        min_bathrooms = self.menu_to_number(self.bathrooms_menu.get())

        favorites_only = bool(self.favorites_switch.get())

        results = dm.filter_properties(self.df, max_price=max_price, city=city,
                                       min_beds=min_bedrooms, min_bath=min_bathrooms)
        if favorites_only:
            results = dm.filter_favorites(results, self.favorites)
        # remembered so the report shows the filters that produced these results
        self.current_filters = {"city": city, "max_price": max_price,
                                "min_beds": min_bedrooms, "min_bath": min_bathrooms,
                                "favorites_only": favorites_only}
        self.display_properties(results)

    def on_reset_click(self):
        """Put every filter back to its default value and show all listings again."""
        self.city_menu.set(dm.ALL_CITIES)
        self.price_slider.set(self.price_slider.cget("to"))
        self.update_price_label(self.price_slider.get())
        self.bedrooms_menu.set("Any")
        self.bathrooms_menu.set("Any")
        self.favorites_switch.deselect()
        self.current_filters = None
        if self.df is not None:
            self.display_properties(self.df)

    # -----------------------------------------------------------------------
    # Favorites (saved in favorites.txt, README: Export & Persistence)
    # -----------------------------------------------------------------------
    def toggle_favorite(self, property_id):
        """Add or remove a favorite, save the file right away and update every star showing it."""
        property_id = int(property_id)
        if property_id in self.favorites:
            self.favorites.remove(property_id)
        else:
            self.favorites.add(property_id)

        try:
            fm.save_favorites(self.favorites)  # saved on every click, so nothing is lost if the app closes
        except ValueError as error:
            messagebox.showerror("Favorites", f"Favorites could not be saved:\n{error}")

        self.update_favorites_switch_label()
        for button in self.favorite_buttons.get(property_id, []):
            if button.winfo_exists():  # the popup may have been closed already
                self.style_favorite_button(button, property_id)

        # In "Favorites only" mode, a removed favorite disappears from the results
        if self.favorites_switch.get() and property_id not in self.favorites:
            self.display_properties(dm.filter_favorites(self.current_results, self.favorites))

    def create_favorite_button(self, parent, property_id, with_text=False):
        """Star button that toggles a favorite. with_text=True adds 'Add to / Remove from favorites'."""
        property_id = int(property_id)
        button = ctk.CTkButton(parent, height=30, width=36 if not with_text else 190,
                               fg_color="transparent", border_width=1,
                               font=(FONT_FAMILY, 16 if not with_text else 13),
                               command=lambda: self.toggle_favorite(property_id))
        button.with_text = with_text
        self.style_favorite_button(button, property_id)
        self.favorite_buttons.setdefault(property_id, []).append(button)
        return button

    def style_favorite_button(self, button, property_id):
        """Filled gold star for favorites, empty star otherwise."""
        is_favorite = property_id in self.favorites
        star = "★" if is_favorite else "☆"
        if button.with_text:
            text = f"{star}  Remove from favorites" if is_favorite else f"{star}  Add to favorites"
        else:
            text = star
        button.configure(text=text, text_color=FAVORITE_COLOR if is_favorite else ("gray20", "gray85"),
                         border_color=FAVORITE_COLOR if is_favorite else CARD_BORDER)

    def update_favorites_switch_label(self):
        self.favorites_switch.configure(text=f"Favorites only ({len(self.favorites)})")

    # -----------------------------------------------------------------------
    # Watermarks (saved in watermarks.json, the photos in images/ are not modified)
    # -----------------------------------------------------------------------
    def set_watermark(self, property_id, text):
        """Keep (or remove, if text is empty) a property's watermark and update its card."""
        property_id = int(property_id)
        if text:
            self.watermarks[property_id] = text
        else:
            self.watermarks.pop(property_id, None)

        try:
            fm.save_watermarks(self.watermarks)
        except ValueError as error:
            messagebox.showerror("Watermark", f"The watermark could not be saved:\n{error}")

        if property_id in self.card_photos:
            label, filename = self.card_photos[property_id]
            if label.winfo_exists():
                label.configure(image=self.get_card_image(filename, text))

    def on_import_csv_click(self):
        """Replace the loaded dataset with a CSV chosen by the user (README: T18)."""
        path = filedialog.askopenfilename(
            parent=self, title="Import a property CSV",
            filetypes=[("CSV file", "*.csv"), ("All files", "*.*")])
        if not path:  # user pressed Cancel
            return
        try:
            new_df = dm.import_csv(path)
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("Import CSV", str(error))  # the current data stays loaded
            return

        self.df = new_df
        self.image_cache.clear()
        self.refresh_filter_options()
        self.on_reset_click()  # default filters and show every imported listing
        messagebox.showinfo("Import CSV",
                            f"{len(new_df)} listings imported from:\n{os.path.basename(path)}")

    def has_results_to_export(self):
        """Show a message and return False when there is nothing on screen to export."""
        if self.current_results is None or self.current_results.empty:
            messagebox.showinfo("Export", "There are no listings to export.\n"
                                          "Change the filters and search again.")
            return False
        return True

    def on_export_csv_click(self):
        """Save the listings currently shown as a CSV file (README: T14, T16)."""
        if not self.has_results_to_export():
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Export results to CSV",
            initialdir=fm.ensure_output_dir(), initialfile=fm.DEFAULT_CSV_NAME,
            defaultextension=".csv", filetypes=[("CSV file", "*.csv")])
        if not path:  # user pressed Cancel
            return
        try:
            fm.export_results_csv(self.current_results, path)
        except ValueError as error:
            messagebox.showerror("Export CSV", str(error))
            return
        messagebox.showinfo("Export CSV",
                            f"{len(self.current_results)} listings exported to:\n{path}")

    def on_generate_report_click(self):
        """Save inspection_report.txt for the listings currently shown (README: T15, T16)."""
        if not self.has_results_to_export():
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Save inspection report",
            initialdir=fm.ensure_output_dir(), initialfile=fm.DEFAULT_REPORT_NAME,
            defaultextension=".txt", filetypes=[("Text file", "*.txt")])
        if not path:  # user pressed Cancel
            return
        try:
            fm.write_report(self.current_results, path, self.current_filters, self.favorites)
        except ValueError as error:
            messagebox.showerror("Generate Report", str(error))
            return
        if messagebox.askyesno("Generate Report", f"Report saved to:\n{path}\n\nOpen it now?"):
            self.open_file(path)

    @staticmethod
    def open_file(path):
        """Open a file with the system's default program (Notepad for .txt on Windows)."""
        try:
            if hasattr(os, "startfile"):
                os.startfile(path)  # Windows
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])
        except OSError as error:
            messagebox.showerror("Open file", f"The file could not be opened:\n{error}")

    @staticmethod
    def menu_to_number(value):
        """Convert an option-menu value to a number: "Any" -> None, "5+" -> 5, "3" -> 3."""
        if value == "Any":
            return None
        return int(value.rstrip("+"))

    # -----------------------------------------------------------------------
    # Results display (cards)
    # -----------------------------------------------------------------------
    def clear_results(self):
        """Remove every card currently shown (and forget their star buttons)."""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.card_photos = {}
        self.favorite_buttons = {
            pid: [b for b in buttons if b.winfo_exists()]
            for pid, buttons in self.favorite_buttons.items()
        }

    def display_properties(self, df):
        """Show one card per listing in a grid, plus the summary statistics."""
        self.clear_results()
        self.current_results = df
        self.update_stats(df)

        if df.empty:
            empty_label = ctk.CTkLabel(self.results_frame,
                                       text="No properties match your criteria.\nTry widening your filters.",
                                       font=FONT_LABEL, text_color=MUTED_TEXT)
            empty_label.grid(row=0, column=0, columnspan=CARD_COLUMNS, pady=60)
            return

        for index, (_, row) in enumerate(df.iterrows()):
            card = self.create_property_card(self.results_frame, row)
            card.grid(row=index // CARD_COLUMNS, column=index % CARD_COLUMNS,
                      padx=8, pady=8, sticky="nsew")

        self.results_frame._parent_canvas.yview_moveto(0)  # scroll back to the top

    def update_stats(self, df):
        """Fill the summary line using data_manager.compute_stats()."""
        stats = dm.compute_stats(df)
        if stats["count"] == 0:
            self.stats_label.configure(text="0 properties found")
            return
        plural = "property" if stats["count"] == 1 else "properties"
        self.stats_label.configure(
            text=f"{stats['count']} {plural} found   •   "
                 f"Avg price ${stats['avg_price']:,.0f}   •   "
                 f"Avg ${stats['avg_price_sqft']:,.0f}/sq ft"
        )

    def create_property_card(self, parent, row):
        """Build a single card: photo on top, then price, address/city and details."""
        card = ctk.CTkFrame(parent, corner_radius=12, fg_color=CARD_COLOR,
                            border_width=1, border_color=CARD_BORDER)

        image = self.get_card_image(row["ImageFileName"], self.watermarks.get(row["ID"], ""))
        photo = ctk.CTkLabel(card, text="", image=image)
        photo.pack(padx=8, pady=(8, 6))
        self.card_photos[int(row["ID"])] = (photo, row["ImageFileName"])

        price = ctk.CTkLabel(card, text=f"${row['Price']:,.0f}", font=FONT_PRICE,
                             text_color=ACCENT)
        price.pack(padx=14, anchor="w")

        address = ctk.CTkLabel(card, text=row["Address"], font=(FONT_FAMILY, 13, "bold"),
                               anchor="w", justify="left", wraplength=CARD_IMAGE_SIZE[0])
        address.pack(padx=14, anchor="w")

        city = ctk.CTkLabel(card, text=row["City"], font=FONT_SMALL, text_color=MUTED_TEXT)
        city.pack(padx=14, anchor="w")

        bathrooms = f"{row['Bathrooms']:g}"  # 2.0 -> "2", 2.5 -> "2.5"
        details = ctk.CTkLabel(
            card,
            text=f"{row['Bedrooms']} bd   •   {bathrooms} ba   •   {row['SqFt']:,} sq ft",
            font=FONT_SMALL
        )
        details.pack(padx=14, pady=(4, 8), anchor="w")

        # Bottom row: "View details" + star (favorite) button
        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(padx=14, pady=(0, 14), fill="x")
        favorite_button = self.create_favorite_button(buttons, row["ID"])
        favorite_button.pack(side="right", padx=(8, 0))
        # pid=row["ID"] stores this card's ID now; without it every button would open the last card
        details_button = ctk.CTkButton(buttons, text="View details", height=30,
                                       command=lambda pid=row["ID"]: self.show_property_popup(pid))
        details_button.pack(side="left", fill="x", expand=True)

        return card

    # -----------------------------------------------------------------------
    # Popups (statistics)
    # -----------------------------------------------------------------------
    def create_popup(self, title):
        """Create a popup window that stays on top of the app until it is closed (Esc closes it)."""
        popup = ctk.CTkToplevel(self)
        popup.title(title)
        popup.resizable(False, False)
        popup.withdraw()  # hidden until its content is built, then show_popup() centers it
        popup.transient(self)  # belongs to the main window (no extra taskbar icon)
        popup.bind("<Escape>", lambda event: popup.destroy())
        return popup

    def show_popup(self, popup):
        """Size the popup to fit its content, center it over the main window and show it."""
        popup.update_idletasks()
        width, height = popup.winfo_reqwidth(), popup.winfo_reqheight()
        x = self.winfo_rootx() + (self.winfo_width() - width) // 2
        y = self.winfo_rooty() + (self.winfo_height() - height) // 2
        # Plain tkinter geometry (pixels) so CustomTkinter does not re-scale the position
        tk.Toplevel.geometry(popup, f"+{max(x, 0)}+{max(y, 0)}")
        popup.deiconify()
        # CTkToplevel needs a short delay on Windows before it can take focus
        popup.after(150, lambda: (popup.lift(), popup.focus_force(), popup.grab_set()))

    @staticmethod
    def add_stat_row(parent, row, label, value, value_color=None):
        """One 'label ........ value' line inside a stats grid."""
        name = ctk.CTkLabel(parent, text=label, font=FONT_LABEL, text_color=MUTED_TEXT)
        name.grid(row=row, column=0, sticky="w", padx=(16, 8), pady=3)
        result = ctk.CTkLabel(parent, text=value, font=(FONT_FAMILY, 13, "bold"),
                              text_color=value_color)
        result.grid(row=row, column=1, sticky="e", padx=(8, 16), pady=3)

    def show_property_popup(self, property_id):
        """Popup with the photo and statistics of one listing (opened by 'View details')."""
        try:
            stats = dm.compute_property_stats(self.df, property_id)
        except ValueError as error:
            messagebox.showerror("Property not found", str(error))
            return

        popup = self.create_popup(f"Property #{stats['id']} - {stats['address']}")

        # Two columns: photo + headline on the left, statistics on the right
        left = ctk.CTkFrame(popup, fg_color="transparent")
        left.grid(row=0, column=0, sticky="n", padx=(20, 10), pady=20)
        right = ctk.CTkFrame(popup, fg_color="transparent")
        right.grid(row=0, column=1, sticky="n", padx=(10, 20), pady=20)

        # Image pane with Upload Photo / Watermark / Save image tools
        self.photo_panel = PhotoPanel(
            left, stats["image"], watermark=self.watermarks.get(stats["id"], ""),
            on_watermark_change=lambda text: self.set_watermark(stats["id"], text))
        self.photo_panel.pack(pady=(0, 10))
        ctk.CTkLabel(left, text=f"${stats['price']:,.0f}", font=(FONT_FAMILY, 24, "bold"),
                     text_color=ACCENT).pack(anchor="w")
        ctk.CTkLabel(left, text=stats["address"], font=FONT_SECTION).pack(anchor="w")
        ctk.CTkLabel(left, text=stats["city"], font=FONT_LABEL,
                     text_color=MUTED_TEXT).pack(anchor="w")

        ctk.CTkLabel(right, text="Property statistics", font=FONT_SECTION).pack(anchor="w", pady=(0, 6))
        table = ctk.CTkFrame(right, corner_radius=10, fg_color=CARD_COLOR,
                             border_width=1, border_color=CARD_BORDER)
        table.pack(fill="x", pady=(0, 12))
        table.grid_columnconfigure(1, weight=1, minsize=150)

        diff = stats["diff_vs_city_pct"]
        if diff > 0:
            diff_text, diff_color = f"{diff:.1f}% above average", NEGATIVE
        elif diff < 0:
            diff_text, diff_color = f"{abs(diff):.1f}% below average", POSITIVE
        else:
            diff_text, diff_color = "Same as average", None

        rows = [
            ("Bedrooms", f"{stats['bedrooms']}", None),
            ("Bathrooms", f"{stats['bathrooms']:g}", None),
            ("Size", f"{stats['sqft']:,} sq ft", None),
            ("Price per sq ft", f"${stats['price_per_sqft']:,.2f}", None),
            (f"Avg price in {stats['city']} ({stats['city_listings']} listings)",
             f"${stats['city_avg_price']:,.0f}", None),
            (f"Avg price per sq ft in {stats['city']}", f"${stats['city_avg_price_sqft']:,.2f}", None),
            ("Compared to city average", diff_text, diff_color),
            ("Price rank (1 = cheapest)", f"{stats['price_rank']} of {stats['total_listings']}", None),
        ]
        for index, (label, value, color) in enumerate(rows):
            self.add_stat_row(table, index, label, value, color)
        # small padding at the top/bottom of the table
        table.grid_rowconfigure(0, pad=12)
        table.grid_rowconfigure(len(rows) - 1, pad=12)

        bottom = ctk.CTkFrame(right, fg_color="transparent")
        bottom.pack(fill="x")
        self.create_favorite_button(bottom, stats["id"], with_text=True).pack(side="left")
        ctk.CTkButton(bottom, text="Close", width=120, command=popup.destroy).pack(side="right")
        self.show_popup(popup)

    def show_overall_stats_popup(self):
        """Popup with the summary statistics of the listings currently shown (README: Analytics)."""
        if self.current_results is None or self.current_results.empty:
            messagebox.showinfo("Statistics", "There are no listings to analyze.\n"
                                              "Change the filters and search again.")
            return

        stats = dm.compute_stats(self.current_results)
        city_stats = dm.compute_city_stats(self.current_results)

        popup = self.create_popup("Statistics - current results")

        ctk.CTkLabel(popup, text="Summary statistics", font=(FONT_FAMILY, 22, "bold")).pack(
            padx=24, pady=(20, 0), anchor="w")
        searched = "all listings" if len(self.current_results) == len(self.df) else "the current search results"
        ctk.CTkLabel(popup, text=f"Based on {searched}", font=FONT_LABEL,
                     text_color=MUTED_TEXT).pack(padx=24, pady=(0, 12), anchor="w")

        # --- Key numbers
        summary = ctk.CTkFrame(popup, corner_radius=10, fg_color=CARD_COLOR,
                               border_width=1, border_color=CARD_BORDER)
        summary.pack(padx=20, pady=(0, 16), fill="x")
        summary.grid_columnconfigure(1, weight=1)
        rows = [
            ("Total listings found", f"{stats['count']}"),
            ("Average price", f"${stats['avg_price']:,.0f}"),
            ("Average price per sq ft", f"${stats['avg_price_sqft']:,.2f}"),
            ("Lowest price", f"${stats['min_price']:,.0f}"),
            ("Highest price", f"${stats['max_price']:,.0f}"),
            ("Average bedrooms", f"{stats['avg_bedrooms']:g}"),
            ("Average bathrooms", f"{stats['avg_bathrooms']:g}"),
        ]
        for index, (label, value) in enumerate(rows):
            self.add_stat_row(summary, index, label, value)
        summary.grid_rowconfigure(0, pad=12)
        summary.grid_rowconfigure(len(rows) - 1, pad=12)

        # --- Average price by city table
        ctk.CTkLabel(popup, text="Average price by city", font=FONT_SECTION).pack(
            padx=24, pady=(0, 6), anchor="w")
        table = ctk.CTkFrame(popup, corner_radius=10, fg_color=CARD_COLOR,
                             border_width=1, border_color=CARD_BORDER)
        table.pack(padx=20, pady=(0, 16), fill="x")
        headers = ["City", "Listings", "Avg price", "Avg $/sq ft"]
        for col, header in enumerate(headers):
            table.grid_columnconfigure(col, weight=1)
            ctk.CTkLabel(table, text=header, font=(FONT_FAMILY, 13, "bold")).grid(
                row=0, column=col, sticky="w" if col == 0 else "e", padx=16, pady=(10, 4))
        for row_index, city in enumerate(city_stats.itertuples(index=False), start=1):
            values = [city.City, f"{city.Listings}", f"${city.AvgPrice:,.0f}", f"${city.AvgPriceSqFt:,.2f}"]
            for col, value in enumerate(values):
                ctk.CTkLabel(table, text=value, font=FONT_LABEL).grid(
                    row=row_index, column=col, sticky="w" if col == 0 else "e", padx=16, pady=2)
        table.grid_rowconfigure(len(city_stats), pad=12)

        ctk.CTkButton(popup, text="Close", width=120, command=popup.destroy).pack(pady=(0, 16))
        self.show_popup(popup)

    def get_card_image(self, filename, watermark=""):
        """
        Return a CTkImage for a card, cropped to CARD_IMAGE_SIZE without stretching,
        with the property's watermark if it has one.
        Falls back to a placeholder when the photo is missing or unreadable (README: T10).
        """
        key = (filename, watermark)
        if key not in self.image_cache:
            picture, _ = ih.load_property_image(filename, placeholder_size=CARD_IMAGE_SIZE)
            picture = ih.crop_to_fill(picture, CARD_IMAGE_SIZE)
            if watermark:  # drawn after cropping, so the text is never cut off
                picture = ih.add_watermark(picture, watermark)
            self.image_cache[key] = ctk.CTkImage(light_image=picture, dark_image=picture,
                                                 size=CARD_IMAGE_SIZE)
        return self.image_cache[key]


class PhotoPanel(ctk.CTkFrame):
    """
    Image display pane used inside the 'View details' popup (README: Photo Viewer & Editing).

    Shows the listing's photo and the photo tools:
        Upload Photo  -> pick a local .jpg/.png with a native file dialog
        Watermark     -> stamp a preset or custom text on the photo
        Save image    -> save the edited photo with a native save dialog
        Reset         -> on an uploaded photo: back to the listing's photo;
                         on the listing's photo: remove its watermark
    A watermark applied to the listing's photo is reported to on_watermark_change, so the
    app can keep it. All Pillow work is done by image_handler.
    """

    def __init__(self, parent, image_filename, watermark="", on_watermark_change=None):
        super().__init__(parent, fg_color="transparent")
        self.image_filename = image_filename
        self.saved_watermark = watermark
        self.on_watermark_change = on_watermark_change

        # base_image  = photo WITHOUT watermark (the listing photo or an uploaded one)
        # current_image = what is shown and saved (base_image + watermark, if any)
        self.original_image, found = ih.load_property_image(image_filename)
        self.base_image = self.original_image
        self.current_image = self.original_image
        self.base_name = image_filename
        self.watermark_text = ""

        # Fixed-size area so the popup does not jump when a photo with another shape is loaded
        self.photo_label = ctk.CTkLabel(self, text="", width=POPUP_IMAGE_SIZE[0],
                                        height=POPUP_IMAGE_SIZE[1], fg_color=CARD_COLOR,
                                        corner_radius=8)
        self.photo_label.pack()

        self.status_label = ctk.CTkLabel(self, text="" if found else "Photo file not found - showing placeholder",
                                         font=FONT_SMALL, text_color=MUTED_TEXT)
        self.status_label.pack(anchor="w", pady=(2, 4))

        # --- Photo tools
        tools = ctk.CTkFrame(self, fg_color="transparent")
        tools.pack(fill="x")
        tools.grid_columnconfigure((0, 1, 2), weight=1, uniform="tools")

        self.watermark_box = ctk.CTkComboBox(tools, values=ih.WATERMARK_PRESETS)  # editable: custom text
        self.watermark_box.set(ih.WATERMARK_PRESETS[0])
        self.watermark_box.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 6), pady=(0, 6))
        ctk.CTkButton(tools, text="Watermark", command=self.on_watermark_click).grid(
            row=0, column=2, sticky="ew", pady=(0, 6))

        ctk.CTkButton(tools, text="Upload Photo", command=self.on_upload_click).grid(
            row=1, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkButton(tools, text="Save image", command=self.on_save_click).grid(
            row=1, column=1, sticky="ew", padx=(0, 6))
        ctk.CTkButton(tools, text="Reset", fg_color="transparent", border_width=1,
                      text_color=("gray20", "gray85"), command=self.on_reset_click).grid(
            row=1, column=2, sticky="ew")

        self.show_listing_photo()

    def show_listing_photo(self):
        """Show the listing's own photo with its saved watermark, if it has one."""
        self.base_image = self.current_image = self.original_image
        self.base_name = self.image_filename
        self.watermark_text = self.saved_watermark
        if self.saved_watermark:
            self.current_image = ih.add_watermark(self.base_image, self.saved_watermark)
            self.watermark_box.set(self.saved_watermark)
            self.status_label.configure(text=f"Watermark: {self.saved_watermark}")
        self.refresh_photo()

    def keep_watermark(self, text):
        """Remember the listing photo's watermark and tell the app."""
        self.saved_watermark = text
        if self.on_watermark_change:
            self.on_watermark_change(text)

    def refresh_photo(self):
        """Show current_image scaled to fit the pane (whole photo, aspect ratio kept)."""
        preview = ih.fit_within(self.current_image, POPUP_IMAGE_SIZE)
        # keep a reference in self, otherwise Python deletes the image and the label goes blank
        self.preview_image = ctk.CTkImage(light_image=preview, dark_image=preview, size=preview.size)
        self.photo_label.configure(image=self.preview_image)

    def on_upload_click(self):
        """Pick a local image with the native open dialog and show it in the pane (tests T11, T12, T16)."""
        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(), title="Choose a property photo",
            filetypes=[("Images", "*.jpg *.jpeg *.png"), ("All files", "*.*")])
        if not path:  # user pressed Cancel
            return
        try:
            image = ih.load_image(path)
        except (ValueError, FileNotFoundError) as error:
            messagebox.showerror("Unsupported image", str(error), parent=self.winfo_toplevel())
            return
        self.base_image = self.current_image = image
        self.base_name = os.path.basename(path)
        self.watermark_text = ""
        self.status_label.configure(text=f"Uploaded: {self.base_name}")
        self.refresh_photo()

    def on_watermark_click(self):
        """Stamp the chosen text on the photo. Applying again replaces the previous watermark."""
        try:
            self.current_image = ih.add_watermark(self.base_image, self.watermark_box.get())
        except ValueError as error:
            messagebox.showwarning("Watermark", str(error), parent=self.winfo_toplevel())
            return
        self.watermark_text = self.watermark_box.get().strip().upper()
        if self.base_image is self.original_image:
            self.keep_watermark(self.watermark_text)
            self.status_label.configure(text=f"Watermark: {self.watermark_text} (kept for this property)")
        else:  # an uploaded photo is only temporary
            self.status_label.configure(text=f"Watermark: {self.watermark_text} (use Save image to keep it)")
        self.refresh_photo()

    def on_save_click(self):
        """Save the current photo with the native save dialog (tests T13, T16)."""
        os.makedirs(ih.OUTPUT_DIR, exist_ok=True)
        path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(), title="Save edited photo",
            initialdir=ih.OUTPUT_DIR,
            initialfile=ih.suggested_filename(self.base_name, self.watermark_text),
            defaultextension=".jpg",
            filetypes=[("JPEG image", "*.jpg *.jpeg"), ("PNG image", "*.png")])
        if not path:  # user pressed Cancel
            return
        try:
            ih.save_image(self.current_image, path)
        except ValueError as error:
            messagebox.showerror("Save image", str(error), parent=self.winfo_toplevel())
            return
        self.status_label.configure(text=f"Saved: {os.path.basename(path)}")
        messagebox.showinfo("Save image", f"Image saved to:\n{path}", parent=self.winfo_toplevel())

    def on_reset_click(self):
        """Uploaded photo -> back to the listing's photo. Listing photo -> remove its watermark."""
        if self.base_image is self.original_image:
            self.keep_watermark("")
        self.status_label.configure(text="")
        self.show_listing_photo()


if __name__ == "__main__":
    app = App()
    app.mainloop()
