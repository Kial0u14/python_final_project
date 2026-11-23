import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Real Estate & Property Explorer")
        self.geometry("1100x650")
        self.minsize(900, 550)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.filters_label = ctk.CTkLabel(self.sidebar, text="Filters", font=("Arial", 20, "bold"))
        self.filters_label.pack(padx=20, pady=(20, 10))

        self.city_label = ctk.CTkLabel(self.sidebar, text="City")
        self.city_label.pack(padx=20, pady=(10, 0), anchor="w")

        self.city_menu = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Miami", "Orlando", "Tampa", "Jacksonville", "Fort Lauderdale"]
        )
        self.city_menu.pack(padx=20, pady=(5, 10), fill="x")

        self.price_label = ctk.CTkLabel(self.sidebar, text="Max price: $500,000")
        self.price_label.pack(padx=20, pady=(10, 0), anchor="w")

        self.price_slider = ctk.CTkSlider(
            self.sidebar, from_=150000, to=900000, number_of_steps=75,
            command=self.update_price_label
        )
        self.price_slider.set(500000)
        self.price_slider.pack(padx=20, pady=(5, 10), fill="x")

        self.bedrooms_label = ctk.CTkLabel(self.sidebar, text="Minimum bedrooms")
        self.bedrooms_label.pack(padx=20, pady=(10, 0), anchor="w")

        self.bedrooms_menu = ctk.CTkOptionMenu(self.sidebar, values=["Any", "1", "2", "3", "4", "5+"])
        self.bedrooms_menu.pack(padx=20, pady=(5, 10), fill="x")

        self.bathrooms_label = ctk.CTkLabel(self.sidebar, text="Minimum bathrooms")
        self.bathrooms_label.pack(padx=20, pady=(10, 0), anchor="w")

        self.bathrooms_menu = ctk.CTkOptionMenu(self.sidebar, values=["Any", "1", "2", "3", "4", "5+"])

        self.bathrooms_menu.pack(padx=20, pady=(5, 10), fill="x")

        self.search_button = ctk.CTkButton(self.sidebar, text="Search", command=self.on_search_click)
        self.search_button.pack(padx=20, pady=20, fill="x")

    
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.title_label = ctk.CTkLabel(self.main_area, text="Find your next home", font=("Arial", 28, "bold"))
        self.title_label.pack(anchor="w")

        self.results_placeholder = ctk.CTkLabel(self.main_area, text="Results will appear here")
        self.results_placeholder.pack(pady=40)

    def update_price_label(self, value):
        self.price_label.configure(text=f"Max price: ${int(value):,}")

    def on_search_click(self):
        city = self.city_menu.get()
        max_price = self.price_slider.get()
        min_bedrooms = self.bedrooms_menu.get()
        min_bathrooms = self.bathrooms_menu.get()
        print("City:", city, "| Max price:", int(max_price),
              "| Min bedrooms:", min_bedrooms, "| Min bathrooms:", min_bathrooms)


if __name__ == "__main__":
    app = App()
    app.mainloop()