import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("400x150")
        self.title("Real Estate & Property Explorer")
        self.geometry("400x350")

        self.title_label = ctk.CTkLabel(self, text="Welcome!, \nPlease select a city from the dropdown menu below:", font=("Arial", 20, "bold"))
        self.title_label.pack(pady=10)

        self.city_menu = ctk.CTkOptionMenu(self, values=["Miami", "Orlando", "Tampa", "Jacksonville", "Fort Lauderdale"])
        self.city_menu.pack(pady=10)

        self.price_label = ctk.CTkLabel(self, text="Max price: $500,000")
        self.price_label.pack(pady=(10, 0))

        self.price_slider = ctk.CTkSlider(
            self, from_=150000, to=900000, number_of_steps=75,
            command=self.update_price_label
        )
        self.price_slider.set(500000)
        self.price_slider.pack(pady=10)

        self.bedrooms_label = ctk.CTkLabel(self, text="Minimum bedrooms:")
        self.bedrooms_label.pack(pady=(10, 0))

        self.bedrooms_menu = ctk.CTkOptionMenu(self, values=["Any", "1", "2", "3", "4", "5+"])
        self.bedrooms_menu.pack(pady=10)

        
        self.search_button = ctk.CTkButton(self, text="Search", command=self.on_search_click)
        self.search_button.pack(padx=20, pady=20)

    def on_search_click(self):
        city = self.city_menu.get()
        max_price = self.price_slider.get()
        min_bedrooms = self.bedrooms_menu.get()
        print("City:", city, "| Max price:", int(max_price), "| Minimum bedrooms:", min_bedrooms)

        self.button = ctk.CTkButton(self, text="my button", command=self.button_callbck)
        self.button.pack(padx=20, pady=20)
    def update_price_label(self, value):
        self.price_label.configure(text=f"Max price: ${int(value):,}")

    def button_callbck(self):
        print("button clicked")
    def on_search_click(self):  
        city = self.city_menu.get()
        max_price = self.price_slider.get()
        print("City:", city, "| Max price:", int(max_price))

app = App()
app.mainloop()
if __name__ == "__main__":
    app = App()
    app.mainloop()