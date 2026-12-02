"""
Course: Python Programming
File: gui.py
Made by: Fernando Arguello, Diedericks Gadea
Date Creation: 11/15/2026
Latest Update: 12/01/2026
Description: Graphical interface (CustomTkinter): sidebar filters, property cards, statistics and details popups, photo panel, favorites, import and export buttons.
"""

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
# Look of the app: change a color or a font here and it changes everywhere
# ---------------------------------------------------------------------------
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 26, "bold")
FONT_SECTION = (FONT_FAMILY, 18, "bold")
FONT_PRICE = (FONT_FAMILY, 18, "bold")
FONT_BOLD = (FONT_FAMILY, 13, "bold")
FONT_LABEL = (FONT_FAMILY, 13)
FONT_SMALL = (FONT_FAMILY, 12)

SIDEBAR_COLOR = ("#EDEFF2", "#1F2228")
CARD_COLOR = ("#FFFFFF", "#2A2E35")
CARD_BORDER = ("#D9DCE1", "#3A3F47")
MUTED_TEXT = ("#5F6670", "#A0A6B0")
NORMAL_TEXT = ("gray20", "gray85")
ACCENT = "#3B8ED0"
POSITIVE = ("#1E8E3E", "#5BC27A")  # green: cheaper than the city average
NEGATIVE = ("#C5221F", "#F28B82")  # red: more expensive than the city average
FAVORITE_COLOR = "#F4B400"         # gold star

CARD_IMAGE_SIZE = (260, 160)   # card photos are cropped to exactly this size
POPUP_IMAGE_SIZE = (420, 300)  # the popup photo is shrunk to fit inside this (not cropped)
CARD_COLUMNS = 3
NUMBER_CHOICES = ["Any", "1", "2", "3", "4", "5+"]  # options of the bedrooms/bathrooms menus


# ---------------------------------------------------------------------------
# Small helpers used by more than one part of the window
# ---------------------------------------------------------------------------
def make_card(parent, radius=12):
    """Rounded frame with a thin border. The property cards and the stats tables use it."""
    return ctk.CTkFrame(parent, corner_radius=radius, fg_color=CARD_COLOR,
                        border_width=1, border_color=CARD_BORDER)


def add_stat_rows(table, rows):
    """Fill a frame with 'label ..... value' lines. Each row is (label, value) or (label, value, color)."""
    table.grid_columnconfigure(1, weight=1, minsize=150)
    for index, (label, value, *color) in enumerate(rows):
        ctk.CTkLabel(table, text=label, font=FONT_LABEL, text_color=MUTED_TEXT).grid(
            row=index, column=0, sticky="w", padx=(16, 8), pady=3)
        ctk.CTkLabel(table, text=value, font=FONT_BOLD, text_color=color[0] if color else None).grid(
            row=index, column=1, sticky="e", padx=(8, 16), pady=3)
    table.grid_rowconfigure(0, pad=12)  # extra space above the first row and below the last one
    table.grid_rowconfigure(len(rows) - 1, pad=12)


# ---------------------------------------------------------------------------
# Photo area of the details popup
# ---------------------------------------------------------------------------
class PhotoPanel(ctk.CTkFrame):
    """The photo of one listing plus the buttons: Watermark, Upload Photo, Save image and Reset.

    All the Pillow work is in image_handler, this class only handles widgets and dialogs.
    A watermark put on the listing's own photo is reported to on_watermark_change so the
    App can keep it (an uploaded photo is only temporary).
    """

    def __init__(self, parent, image_filename, watermark="", on_watermark_change=None):
        super().__init__(parent, fg_color="transparent")
        self.window = self.winfo_toplevel()  # the popup, so dialogs and messages open on top of it
        self.image_filename = image_filename
        self.saved_watermark = watermark
        self.on_watermark_change = on_watermark_change

        # We keep three versions of the photo:
        #   original_image: the listing's photo, never changes (Reset goes back to it)
        #   base_image:     the photo we edit (the original, or one the user uploaded)
        #   current_image:  base_image + watermark, this is what we show and save
        self.original_image, found = ih.load_property_image(image_filename)
        self.base_image = self.current_image = self.original_image
        self.base_name = image_filename
        self.watermark_text = ""

        # Fixed size, so the popup does not jump when a photo with another shape is shown
        self.photo_label = ctk.CTkLabel(self, text="", width=POPUP_IMAGE_SIZE[0], height=POPUP_IMAGE_SIZE[1],
                                        fg_color=CARD_COLOR, corner_radius=8)
        self.photo_label.pack()
        self.status_label = ctk.CTkLabel(self, font=FONT_SMALL, text_color=MUTED_TEXT,
                                         text="" if found else "Photo file not found - showing placeholder")
        self.status_label.pack(anchor="w", pady=(2, 4))

        tools = ctk.CTkFrame(self, fg_color="transparent")
        tools.pack(fill="x")
        tools.grid_columnconfigure((0, 1, 2), weight=1, uniform="tools")
        self.watermark_box = ctk.CTkComboBox(tools, values=ih.WATERMARK_PRESETS)  # also lets you type
        self.watermark_box.set(ih.WATERMARK_PRESETS[0])
        self.watermark_box.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 6), pady=(0, 6))
        ctk.CTkButton(tools, text="Watermark", command=self.on_watermark_click).grid(
            row=0, column=2, sticky="ew", pady=(0, 6))
        ctk.CTkButton(tools, text="Upload Photo", command=self.on_upload_click).grid(
            row=1, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkButton(tools, text="Save image", command=self.on_save_click).grid(
            row=1, column=1, sticky="ew", padx=(0, 6))
        ctk.CTkButton(tools, text="Reset", fg_color="transparent", border_width=1, text_color=NORMAL_TEXT,
                      command=self.on_reset_click).grid(row=1, column=2, sticky="ew")

        self.show_listing_photo()

    def refresh_photo(self):
        """Show current_image shrunk to fit the pane (the whole photo, same proportions)."""
        preview = ih.fit_within(self.current_image, POPUP_IMAGE_SIZE)
        # We store it in self: if Python deletes the image object the label goes blank.
        self.preview_image = ctk.CTkImage(light_image=preview, dark_image=preview, size=preview.size)
        self.photo_label.configure(image=self.preview_image)

    def show_listing_photo(self):
        """Show the listing's own photo, with its saved watermark if it has one."""
        self.base_image = self.current_image = self.original_image
        self.base_name = self.image_filename
        self.watermark_text = self.saved_watermark
        if self.saved_watermark:
            self.current_image = ih.add_watermark(self.base_image, self.saved_watermark)
            self.watermark_box.set(self.saved_watermark)
            self.status_label.configure(text=f"Watermark: {self.saved_watermark}")
        self.refresh_photo()

    def keep_watermark(self, text):
        """Remember the listing photo's watermark and tell the App so it saves it."""
        self.saved_watermark = text
        if self.on_watermark_change:
            self.on_watermark_change(text)

    def on_watermark_click(self):
        """Put the chosen text on the photo (a new watermark replaces the previous one)."""
        try:
            self.current_image = ih.add_watermark(self.base_image, self.watermark_box.get())
        except ValueError as error:
            messagebox.showwarning("Watermark", str(error), parent=self.window)
            return
        self.watermark_text = self.watermark_box.get().strip().upper()
        if self.base_image is self.original_image:  # "is": the same photo object, not just equal pixels
            self.keep_watermark(self.watermark_text)
            note = "kept for this property"
        else:
            note = "use Save image to keep it"
        self.status_label.configure(text=f"Watermark: {self.watermark_text} ({note})")
        self.refresh_photo()

    def on_upload_click(self):
        """Pick a photo from the computer and show it here (only until the popup is closed)."""
        path = filedialog.askopenfilename(
            parent=self.window, title="Choose a property photo",
            filetypes=[("Images", "*.jpg *.jpeg *.png"), ("All files", "*.*")])
        if not path:  # the user pressed Cancel
            return
        try:
            image = ih.load_image(path)
        except (ValueError, FileNotFoundError) as error:
            messagebox.showerror("Unsupported image", str(error), parent=self.window)
            return
        self.base_image = self.current_image = image
        self.base_name = os.path.basename(path)
        self.watermark_text = ""
        self.status_label.configure(text=f"Uploaded: {self.base_name}")
        self.refresh_photo()

    def on_save_click(self):
        """Save what we are showing (with the watermark) as a new image file."""
        path = filedialog.asksaveasfilename(
            parent=self.window, title="Save edited photo", initialdir=fm.ensure_output_dir(),
            initialfile=ih.suggested_filename(self.base_name, self.watermark_text),
            defaultextension=".jpg", filetypes=[("JPEG image", "*.jpg *.jpeg"), ("PNG image", "*.png")])
        if not path:  # the user pressed Cancel
            return
        try:
            ih.save_image(self.current_image, path)
        except ValueError as error:
            messagebox.showerror("Save image", str(error), parent=self.window)
            return
        self.status_label.configure(text=f"Saved: {os.path.basename(path)}")
        messagebox.showinfo("Save image", f"Image saved to:\n{path}", parent=self.window)

    def on_reset_click(self):
        """On an uploaded photo: go back to the listing's photo. On the listing's photo: remove its watermark."""
        if self.base_image is self.original_image:
            self.keep_watermark("")
        self.status_label.configure(text="")
        self.show_listing_photo()


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------
class App(ctk.CTk):
    # ----- Startup ---------------------------------------------------------
    def __init__(self):
        super().__init__()
        self.title("Real Estate & Property Explorer")
        self.geometry("1150x700")  # the size we get when the user un-maximizes the window
        self.minsize(950, 600)
        self.after(0, self.maximize_window)  # the window has to exist first, or CustomTkinter resizes it back

        self.grid_columnconfigure(1, weight=1)  # column 1 (the results) takes all the free space
        self.grid_rowconfigure(0, weight=1)

        # The data, and what we have to remember between clicks
        self.df = self.load_properties()         # all the listings
        self.current_results = self.df           # what is on screen now (statistics and exports use it)
        self.current_filters = None              # filters of the last search, for the report
        self.favorites = fm.load_favorites()     # set of favorite IDs
        self.watermarks = fm.load_watermarks()   # {ID: watermark text}
        self.favorite_buttons = {}               # ID -> the star buttons showing it (card and popup)
        self.card_photos = {}                    # ID -> (photo label of its card, file name)
        self.image_cache = {}                    # (file name, watermark) -> card image, so we read each photo once

        self.build_sidebar()
        self.build_main_area()
        if self.df is not None:
            self.display_properties(self.df)

    def maximize_window(self):
        """Open maximized but with the normal title bar ('zoomed' on Windows, '-zoomed' on Linux)."""
        try:
            self.state("zoomed")
        except Exception:
            self.attributes("-zoomed", True)

    def load_properties(self):
        """Load properties.csv. If it fails we show the message and the app opens empty."""
        try:
            return dm.load_data()
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("Data error", str(error))
            return None

    # ----- Layout ----------------------------------------------------------
    def build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=SIDEBAR_COLOR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)  # keep the fixed width
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="Filters", font=FONT_SECTION).pack(padx=20, pady=(24, 12), anchor="w")
        self.city_menu = self.add_filter_menu("City", [dm.ALL_CITIES])

        self.price_label = ctk.CTkLabel(self.sidebar, text="", font=FONT_LABEL)
        self.price_label.pack(padx=20, pady=(8, 0), anchor="w")
        self.price_slider = ctk.CTkSlider(self.sidebar, command=self.update_price_label)
        self.price_slider.pack(padx=20, pady=(4, 10), fill="x")
        self.refresh_filter_options()  # the city list and the slider range come from the data

        self.bedrooms_menu = self.add_filter_menu("Minimum bedrooms", NUMBER_CHOICES)
        self.bathrooms_menu = self.add_filter_menu("Minimum bathrooms", NUMBER_CHOICES)

        self.favorites_switch = ctk.CTkSwitch(self.sidebar, text="", font=FONT_LABEL)
        self.favorites_switch.pack(padx=20, pady=(10, 0), anchor="w")
        self.update_favorites_switch_label()

        self.search_button = self.add_sidebar_button("Search", self.on_search_click, height=36,
                                                     font=(FONT_FAMILY, 14, "bold"), pady=(20, 8))
        self.reset_button = self.add_sidebar_button("Reset filters", self.on_reset_click, pady=(0, 20),
                                                    fg_color="transparent", border_width=1,
                                                    text_color=NORMAL_TEXT)

        # These three work with the listings that are on screen
        ctk.CTkLabel(self.sidebar, text="Analytics & Export", font=FONT_SECTION).pack(
            padx=20, pady=(12, 8), anchor="w")
        self.stats_button = self.add_sidebar_button("View statistics", self.show_overall_stats_popup)
        self.report_button = self.add_sidebar_button("Generate Report", self.on_generate_report_click)
        self.export_button = self.add_sidebar_button("Export CSV", self.on_export_csv_click, pady=(0, 20))

    def add_filter_menu(self, text, values):
        """A label with a dropdown under it, at the bottom of the sidebar."""
        ctk.CTkLabel(self.sidebar, text=text, font=FONT_LABEL).pack(padx=20, pady=(8, 0), anchor="w")
        menu = ctk.CTkOptionMenu(self.sidebar, values=values)
        menu.pack(padx=20, pady=(4, 10), fill="x")
        return menu

    def add_sidebar_button(self, text, command, height=32, pady=(0, 8), **style):
        """A full-width button at the bottom of the sidebar (style is passed to CTkButton)."""
        button = ctk.CTkButton(self.sidebar, text=text, command=command, height=height, **style)
        button.pack(padx=20, pady=pady, fill="x")
        return button

    def refresh_filter_options(self):
        """Fill the city list and the price slider range from the loaded data."""
        if self.df is None:
            cities, low, high = [dm.ALL_CITIES], 150000, 900000
        else:
            cities = dm.get_cities(self.df)
            low = int(self.df["Price"].min() // 10000 * 10000)       # round down to a multiple of 10,000
            high = int(-(-self.df["Price"].max() // 10000) * 10000)  # round up (the double minus is a ceiling)
        high = max(high, low + 10000)  # the slider needs two different ends

        self.city_menu.configure(values=cities)
        self.city_menu.set(dm.ALL_CITIES)
        self.price_slider.configure(from_=low, to=high, number_of_steps=(high - low) // 10000)
        self.price_slider.set(high)
        self.update_price_label(high)

    def build_main_area(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)  # the cards get the free height

        ctk.CTkLabel(main, text="Find your next home", font=FONT_TITLE).grid(row=0, column=0, sticky="w")
        self.import_button = ctk.CTkButton(main, text="Import CSV", width=130, height=32,
                                           command=self.on_import_csv_click)
        self.import_button.grid(row=0, column=1, sticky="e")

        # The one-line summary of the listings on screen
        self.stats_label = ctk.CTkLabel(main, text="", font=FONT_LABEL, text_color=MUTED_TEXT)
        self.stats_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 12))

        self.results_frame = ctk.CTkScrollableFrame(main, fg_color="transparent")  # holds the cards
        self.results_frame.grid(row=2, column=0, columnspan=2, sticky="nsew")
        for column in range(CARD_COLUMNS):
            self.results_frame.grid_columnconfigure(column, weight=1, uniform="cards")

    # ----- Search ----------------------------------------------------------
    def update_price_label(self, value):
        self.price_label.configure(text=f"Max price: ${int(value):,}")

    @staticmethod
    def menu_to_number(value):
        """Menu text to number for the filters: 'Any' -> None (no filter), '5+' -> 5, '3' -> 3."""
        return None if value == "Any" else int(value.rstrip("+"))

    def on_search_click(self):
        """Read the sidebar, filter the data with dm and show the matching cards."""
        if self.df is None:
            messagebox.showerror("Data error", "No property data is loaded.")
            return

        city, max_price = self.city_menu.get(), self.price_slider.get()
        min_beds = self.menu_to_number(self.bedrooms_menu.get())
        min_baths = self.menu_to_number(self.bathrooms_menu.get())
        favorites_only = bool(self.favorites_switch.get())

        results = dm.filter_properties(self.df, max_price=max_price, city=city,
                                       min_beds=min_beds, min_bath=min_baths)
        if favorites_only:
            results = dm.filter_favorites(results, self.favorites)
        # We keep the filters so the report can say what was searched
        self.current_filters = {"city": city, "max_price": max_price, "min_beds": min_beds,
                                "min_bath": min_baths, "favorites_only": favorites_only}
        self.display_properties(results)

    def on_reset_click(self):
        """Put every filter back to its default and show all the listings."""
        self.city_menu.set(dm.ALL_CITIES)
        self.price_slider.set(self.price_slider.cget("to"))
        self.update_price_label(self.price_slider.get())
        self.bedrooms_menu.set("Any")
        self.bathrooms_menu.set("Any")
        self.favorites_switch.deselect()
        self.current_filters = None
        if self.df is not None:
            self.display_properties(self.df)

    # ----- Property cards --------------------------------------------------
    def display_properties(self, df):
        """Draw one card per listing (3 per row) and update the summary line."""
        self.clear_results()
        self.current_results = df
        self.update_stats(df)

        if df.empty:
            ctk.CTkLabel(self.results_frame, font=FONT_LABEL, text_color=MUTED_TEXT,
                         text="No properties match your criteria.\nTry widening your filters.").grid(
                row=0, column=0, columnspan=CARD_COLUMNS, pady=60)
            return

        for index, (_, row) in enumerate(df.iterrows()):
            card = self.create_property_card(self.results_frame, row)
            card.grid(row=index // CARD_COLUMNS, column=index % CARD_COLUMNS, padx=8, pady=8, sticky="nsew")
        self.results_frame._parent_canvas.yview_moveto(0)  # scroll back to the top

    def clear_results(self):
        """Remove the cards on screen (and forget their widgets)."""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.card_photos = {}
        self.favorite_buttons = {pid: [b for b in buttons if b.winfo_exists()]  # keep the popup stars
                                 for pid, buttons in self.favorite_buttons.items()}

    def update_stats(self, df):
        """The one-line summary under the title."""
        stats = dm.compute_stats(df)
        if stats["count"] == 0:
            self.stats_label.configure(text="0 properties found")
            return
        word = "property" if stats["count"] == 1 else "properties"
        self.stats_label.configure(text=f"{stats['count']} {word} found   •   "
                                        f"Avg price ${stats['avg_price']:,.0f}   •   "
                                        f"Avg ${stats['avg_price_sqft']:,.0f}/sq ft")

    def create_property_card(self, parent, row):
        """One card: photo, price, address, city, details and the two buttons."""
        card = make_card(parent)

        photo = ctk.CTkLabel(card, text="", image=self.get_card_image(
            row["ImageFileName"], self.watermarks.get(row["ID"], "")))
        photo.pack(padx=8, pady=(8, 6))
        self.card_photos[int(row["ID"])] = (photo, row["ImageFileName"])  # set_watermark updates this label

        ctk.CTkLabel(card, text=f"${row['Price']:,.0f}", font=FONT_PRICE, text_color=ACCENT).pack(padx=14, anchor="w")
        ctk.CTkLabel(card, text=row["Address"], font=FONT_BOLD, anchor="w", justify="left",
                     wraplength=CARD_IMAGE_SIZE[0]).pack(padx=14, anchor="w")
        ctk.CTkLabel(card, text=row["City"], font=FONT_SMALL, text_color=MUTED_TEXT).pack(padx=14, anchor="w")
        # {:g} prints 2.0 as "2" and 2.5 as "2.5"
        ctk.CTkLabel(card, font=FONT_SMALL, text=f"{row['Bedrooms']} bd   •   {row['Bathrooms']:g} ba   •   "
                                                 f"{row['SqFt']:,} sq ft").pack(padx=14, pady=(4, 8), anchor="w")

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(padx=14, pady=(0, 14), fill="x")
        self.create_favorite_button(buttons, row["ID"]).pack(side="right", padx=(8, 0))
        # pid=row["ID"] saves this card's ID right now. Without it, every button would
        # use the last ID of the loop and open the last property.
        ctk.CTkButton(buttons, text="View details", height=30,
                      command=lambda pid=row["ID"]: self.show_property_popup(pid)).pack(
            side="left", fill="x", expand=True)
        return card

    def get_card_image(self, filename, watermark=""):
        """Card photo cropped to CARD_IMAGE_SIZE, with its watermark if it has one (cached)."""
        key = (filename, watermark)
        if key not in self.image_cache:
            picture, _ = ih.load_property_image(filename, placeholder_size=CARD_IMAGE_SIZE)
            picture = ih.crop_to_fill(picture, CARD_IMAGE_SIZE)
            if watermark:  # after cropping, so the text is not cut off
                picture = ih.add_watermark(picture, watermark)
            self.image_cache[key] = ctk.CTkImage(light_image=picture, dark_image=picture, size=CARD_IMAGE_SIZE)
        return self.image_cache[key]

    # ----- Favorites (saved in favorites.txt) ------------------------------
    def toggle_favorite(self, property_id):
        """Add or remove a favorite, save the file and update every star that shows it."""
        property_id = int(property_id)
        self.favorites.symmetric_difference_update({property_id})  # adds it if missing, removes it if there
        try:
            fm.save_favorites(self.favorites)  # we save on every click so nothing is lost if the app closes
        except ValueError as error:
            messagebox.showerror("Favorites", f"Favorites could not be saved:\n{error}")

        self.update_favorites_switch_label()
        for button in self.favorite_buttons.get(property_id, []):
            if button.winfo_exists():  # the popup may be closed already
                self.style_favorite_button(button, property_id)
        # With "Favorites only" on, a card that is no longer a favorite disappears
        if self.favorites_switch.get() and property_id not in self.favorites:
            self.display_properties(dm.filter_favorites(self.current_results, self.favorites))

    def create_favorite_button(self, parent, property_id, with_text=False):
        """The star button of a card (or the wide 'Add to favorites' button of the popup)."""
        property_id = int(property_id)
        button = ctk.CTkButton(parent, height=30, width=190 if with_text else 36, fg_color="transparent",
                               border_width=1, font=(FONT_FAMILY, 13 if with_text else 16),
                               command=lambda: self.toggle_favorite(property_id))
        button.with_text = with_text
        self.style_favorite_button(button, property_id)
        self.favorite_buttons.setdefault(property_id, []).append(button)  # so toggle_favorite finds it
        return button

    def style_favorite_button(self, button, property_id):
        """Gold filled star for a favorite, empty star for the rest."""
        is_favorite = property_id in self.favorites
        star = "★" if is_favorite else "☆"
        text = star
        if button.with_text:
            text = f"{star}  " + ("Remove from favorites" if is_favorite else "Add to favorites")
        button.configure(text=text, text_color=FAVORITE_COLOR if is_favorite else NORMAL_TEXT,
                         border_color=FAVORITE_COLOR if is_favorite else CARD_BORDER)

    def update_favorites_switch_label(self):
        self.favorites_switch.configure(text=f"Favorites only ({len(self.favorites)})")

    # ----- Watermarks (saved in watermarks.json) ---------------------------
    def set_watermark(self, property_id, text):
        """Keep a property's watermark (or remove it if text is empty) and refresh its card."""
        property_id = int(property_id)
        if text:
            self.watermarks[property_id] = text
        else:
            self.watermarks.pop(property_id, None)
        try:
            fm.save_watermarks(self.watermarks)  # we only save the text, the photo in images/ is untouched
        except ValueError as error:
            messagebox.showerror("Watermark", f"The watermark could not be saved:\n{error}")

        if property_id in self.card_photos:
            label, filename = self.card_photos[property_id]
            if label.winfo_exists():
                label.configure(image=self.get_card_image(filename, text))

    # ----- Popups ----------------------------------------------------------
    def create_popup(self, title):
        """An empty popup, hidden until show_popup() because we build it first and then center it."""
        popup = ctk.CTkToplevel(self)
        popup.title(title)
        popup.resizable(False, False)
        popup.withdraw()
        popup.transient(self)  # belongs to the main window (no extra icon in the taskbar)
        popup.bind("<Escape>", lambda event: popup.destroy())
        return popup

    def show_popup(self, popup):
        """Fit the popup to its content, center it over the main window and show it."""
        popup.update_idletasks()
        width, height = popup.winfo_reqwidth(), popup.winfo_reqheight()
        x = self.winfo_rootx() + (self.winfo_width() - width) // 2
        y = self.winfo_rooty() + (self.winfo_height() - height) // 2
        tk.Toplevel.geometry(popup, f"+{max(x, 0)}+{max(y, 0)}")  # the plain tkinter call, in real pixels
        popup.deiconify()
        # On Windows a CTkToplevel needs a short delay before it can take the focus
        popup.after(150, lambda: (popup.lift(), popup.focus_force(), popup.grab_set()))  # grab_set = modal

    def show_property_popup(self, property_id):
        """'View details': photo tools on the left, the statistics of that house on the right."""
        try:
            stats = dm.compute_property_stats(self.df, property_id)
        except ValueError as error:
            messagebox.showerror("Property not found", str(error))
            return

        popup = self.create_popup(f"Property #{stats['id']} - {stats['address']}")
        left = ctk.CTkFrame(popup, fg_color="transparent")
        left.grid(row=0, column=0, sticky="n", padx=(20, 10), pady=20)
        right = ctk.CTkFrame(popup, fg_color="transparent")
        right.grid(row=0, column=1, sticky="n", padx=(10, 20), pady=20)

        self.photo_panel = PhotoPanel(
            left, stats["image"], watermark=self.watermarks.get(stats["id"], ""),
            on_watermark_change=lambda text: self.set_watermark(stats["id"], text))
        self.photo_panel.pack(pady=(0, 10))
        ctk.CTkLabel(left, text=f"${stats['price']:,.0f}", font=(FONT_FAMILY, 24, "bold"),
                     text_color=ACCENT).pack(anchor="w")
        ctk.CTkLabel(left, text=stats["address"], font=FONT_SECTION).pack(anchor="w")
        ctk.CTkLabel(left, text=stats["city"], font=FONT_LABEL, text_color=MUTED_TEXT).pack(anchor="w")

        diff = stats["diff_vs_city_pct"]  # positive = more expensive than the city average
        if diff > 0:
            versus = (f"{diff:.1f}% above average", NEGATIVE)
        elif diff < 0:
            versus = (f"{abs(diff):.1f}% below average", POSITIVE)
        else:
            versus = ("Same as average",)
        city = stats["city"]

        ctk.CTkLabel(right, text="Property statistics", font=FONT_SECTION).pack(anchor="w", pady=(0, 6))
        table = make_card(right, radius=10)
        table.pack(fill="x", pady=(0, 12))
        add_stat_rows(table, [
            ("Bedrooms", f"{stats['bedrooms']}"),
            ("Bathrooms", f"{stats['bathrooms']:g}"),
            ("Size", f"{stats['sqft']:,} sq ft"),
            ("Price per sq ft", f"${stats['price_per_sqft']:,.2f}"),
            (f"Avg price in {city} ({stats['city_listings']} listings)", f"${stats['city_avg_price']:,.0f}"),
            (f"Avg price per sq ft in {city}", f"${stats['city_avg_price_sqft']:,.2f}"),
            ("Compared to city average", *versus),
            ("Price rank (1 = cheapest)", f"{stats['price_rank']} of {stats['total_listings']}"),
        ])

        bottom = ctk.CTkFrame(right, fg_color="transparent")
        bottom.pack(fill="x")
        self.create_favorite_button(bottom, stats["id"], with_text=True).pack(side="left")
        ctk.CTkButton(bottom, text="Close", width=120, command=popup.destroy).pack(side="right")
        self.show_popup(popup)

    def show_overall_stats_popup(self):
        """'View statistics': summary numbers and the average price by city of what is on screen."""
        if self.current_results is None or self.current_results.empty:
            messagebox.showinfo("Statistics", "There are no listings to analyze.\n"
                                              "Change the filters and search again.")
            return

        stats = dm.compute_stats(self.current_results)
        popup = self.create_popup("Statistics - current results")
        everything = len(self.current_results) == len(self.df)
        ctk.CTkLabel(popup, text="Summary statistics", font=(FONT_FAMILY, 22, "bold")).pack(
            padx=24, pady=(20, 0), anchor="w")
        ctk.CTkLabel(popup, font=FONT_LABEL, text_color=MUTED_TEXT,
                     text=f"Based on {'all listings' if everything else 'the current search results'}").pack(
            padx=24, pady=(0, 12), anchor="w")

        summary = make_card(popup, radius=10)
        summary.pack(padx=20, pady=(0, 16), fill="x")
        add_stat_rows(summary, [
            ("Total listings found", f"{stats['count']}"),
            ("Average price", f"${stats['avg_price']:,.0f}"),
            ("Average price per sq ft", f"${stats['avg_price_sqft']:,.2f}"),
            ("Lowest price", f"${stats['min_price']:,.0f}"),
            ("Highest price", f"${stats['max_price']:,.0f}"),
            ("Average bedrooms", f"{stats['avg_bedrooms']:g}"),
            ("Average bathrooms", f"{stats['avg_bathrooms']:g}"),
        ])

        # City table: the first row is the header, then one row per city
        ctk.CTkLabel(popup, text="Average price by city", font=FONT_SECTION).pack(padx=24, pady=(0, 6), anchor="w")
        table = make_card(popup, radius=10)
        table.pack(padx=20, pady=(0, 16), fill="x")
        rows = [("City", "Listings", "Avg price", "Avg $/sq ft")] + [
            (c.City, c.Listings, f"${c.AvgPrice:,.0f}", f"${c.AvgPriceSqFt:,.2f}")
            for c in dm.compute_city_stats(self.current_results).itertuples(index=False)]
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                ctk.CTkLabel(table, text=str(value), font=FONT_BOLD if r == 0 else FONT_LABEL).grid(
                    row=r, column=c, sticky="w" if c == 0 else "e", padx=16, pady=(10, 4) if r == 0 else 2)
        for c in range(4):
            table.grid_columnconfigure(c, weight=1)
        table.grid_rowconfigure(len(rows) - 1, pad=12)

        ctk.CTkButton(popup, text="Close", width=120, command=popup.destroy).pack(pady=(0, 16))
        self.show_popup(popup)

    # ----- Import and export -----------------------------------------------
    def on_import_csv_click(self):
        """Replace the loaded listings with the CSV the user picks."""
        path = filedialog.askopenfilename(parent=self, title="Import a property CSV",
                                          filetypes=[("CSV file", "*.csv"), ("All files", "*.*")])
        if not path:  # the user pressed Cancel
            return
        try:
            new_df = dm.import_csv(path)
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("Import CSV", str(error))  # we keep the data we already had
            return

        self.df = new_df
        self.image_cache.clear()
        self.refresh_filter_options()
        self.on_reset_click()  # default filters, and it shows every imported listing
        messagebox.showinfo("Import CSV", f"{len(new_df)} listings imported from:\n{os.path.basename(path)}")

    def ask_export_path(self, title, filename, extension, kind):
        """Ask where to save an export. Returns '' if there is nothing to export or the user cancels."""
        if self.current_results is None or self.current_results.empty:
            messagebox.showinfo("Export", "There are no listings to export.\n"
                                          "Change the filters and search again.")
            return ""
        return filedialog.asksaveasfilename(
            parent=self, title=title, initialdir=fm.ensure_output_dir(), initialfile=filename,
            defaultextension=extension, filetypes=[(kind, f"*{extension}")])

    def on_export_csv_click(self):
        """Save the listings on screen as a CSV file."""
        path = self.ask_export_path("Export results to CSV", fm.DEFAULT_CSV_NAME, ".csv", "CSV file")
        if not path:
            return
        try:
            fm.export_results_csv(self.current_results, path)
        except ValueError as error:
            messagebox.showerror("Export CSV", str(error))
            return
        messagebox.showinfo("Export CSV", f"{len(self.current_results)} listings exported to:\n{path}")

    def on_generate_report_click(self):
        """Save the inspection report of the listings on screen and offer to open it."""
        path = self.ask_export_path("Save inspection report", fm.DEFAULT_REPORT_NAME, ".txt", "Text file")
        if not path:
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
        """Open a file with the program the computer uses for it (Notepad for .txt on Windows)."""
        try:
            if hasattr(os, "startfile"):  # only exists on Windows
                os.startfile(path)
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])
        except OSError as error:
            messagebox.showerror("Open file", f"The file could not be opened:\n{error}")
