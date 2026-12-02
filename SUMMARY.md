# 📘 Project Guide: Understanding and Presenting the Project

**Interactive Real Estate & Property Explorer**
Keiser University · Python Programming, Fall 2026 · Final Project
**Team:** Fernando Arguello · Diedrick Gadea · **Instructor:** Miss Tania Castro
**Submission date:** December 2, 2026

> This document explains the whole project from zero. Read it top to bottom once, run the app while you read, then practice with sections 10–12.

## Contents

1. [The project in one minute](#1-the-project-in-one-minute)
2. [Run it first](#2-run-it-first)
3. [Python concepts you need](#3-python-concepts-you-need)
4. [How the project is organized](#4-how-the-project-is-organized)
5. [What happens when you use the app](#5-what-happens-when-you-use-the-app)
6. [`data_manager.py`: the data](#6-data_managerpy-the-data)
7. [`image_handler.py`: the photos](#7-image_handlerpy-the-photos)
8. [`file_manager.py`: the files](#8-file_managerpy-the-files)
9. [`gui.py` and `main.py`: the window](#9-guipy-and-mainpy-the-window)
10. [Presentation script and live demo](#10-presentation-script-and-live-demo)
11. [Questions the instructor may ask](#11-questions-the-instructor-may-ask)
12. [Study plan and cheat sheet](#12-study-plan-and-cheat-sheet)
13. [Requirements, testing, limitations, and pending work](#13-requirements-testing-limitations-and-pending-work)

---

## 1. The project in one minute

It is a **desktop app** to browse house listings. The user can:

| Action | What happens |
|---|---|
| Open the app | 20 listings appear as **cards** with photos |
| Filter | By city, maximum price, minimum bedrooms, minimum bathrooms, favorites only |
| **View statistics** | Totals, averages, and the average price by city |
| **View details** | One property's photo and how it compares with its city |
| Edit a photo | Upload another image, add a watermark, save it |
| **Export CSV** / **Generate Report** | Save the results as a spreadsheet file or a text report |
| ☆ Favorite | Mark properties; they are remembered after closing the app |
| **Import CSV** | Load a different property file |

The project combines the four areas the assignment asks for:

| Area | Library | File |
|---|---|---|
| Graphical interface | `customtkinter` / `tkinter` | `gui.py` |
| Data analysis | `pandas` | `data_manager.py` |
| Image processing | `Pillow` (`PIL`) | `image_handler.py` |
| File input/output | `filedialog`, `os`, text files | `file_manager.py` |

---

## 2. Run it first

From the project folder:

```bash
git pull
pip install -r requirements.txt
python main.py
```

- If it says `No module named 'pandas'`, your computer has more than one Python. On Windows try `py -m pip install -r requirements.txt` and then `py main.py`.
- Present with the window **maximized** (it opens that way).

---

## 3. Python concepts you need

| Concept | Plain explanation | Example from the project |
|---|---|---|
| **Module** | A `.py` file whose functions other files can `import` | `import data_manager as dm` |
| **Function** | A named block of code that receives values and returns a result | `dm.filter_properties(df, ...)` |
| **Class / object** | A blueprint that groups data and functions. `self` means "this object" | `class App(ctk.CTk)` |
| **Inheritance** | A class that reuses another class and adds to it | `App` is a window (`ctk.CTk`) with our widgets added |
| **DataFrame** | A pandas table with rows and columns, like a spreadsheet | `self.df` holds the listings |
| **Boolean mask** | A column of `True`/`False` used to select rows | `df["Price"] <= max_price` |
| **Widget** | Anything on screen: button, label, slider, menu | `ctk.CTkButton(...)` |
| **Event / callback** | A function that runs when the user does something | `command=self.on_search_click` |
| **`mainloop()`** | The loop that keeps the window open and waits for clicks | `main.py` |
| **Exception** | An error that can be **raised** and **caught** with `try/except` | `raise ValueError("...")` |
| **Set** | A collection without duplicates | `self.favorites = {2, 5}` |
| **Dictionary** | Pairs of name → value | The result of `compute_stats()` |
| **`lambda`** | A small function written in one line | The **View details** buttons |

---

## 4. How the project is organized

```
python_final_project/
├── main.py            Starts the app
├── gui.py             The window, buttons, cards, popups
├── data_manager.py    pandas: load, check, filter, statistics
├── image_handler.py   Pillow: open, resize, watermark, save photos
├── file_manager.py    Export CSV, report, favorites
├── properties.csv     20 property listings
├── images/            house1.jpg … house20.jpg
├── output/            Suggested folder for exported files (created on your computer)
├── favorites.txt      Created when you star a property
├── watermarks.json    Created when you watermark a property
├── requirements.txt   Libraries to install
├── .gitignore         Files git should not upload
├── README.md          The official project report
└── SUMMARY.md         This guide
```

### Architecture

```
                 main.py
                    │ creates
                 gui.py   (shows things, reacts to clicks)
        ┌───────────┼──────────────┐
  data_manager  image_handler  file_manager
   (pandas)       (Pillow)     (CSV / TXT)
        │           │              │
 properties.csv   images/    output/, favorites.txt
```

**The most important idea of the project:** each file has **one job**.
- `gui.py` never calculates statistics, edits pixels, or writes files itself. It asks another module.
- The other three modules never show windows. This is why they can be tested on their own.

**Error rule:** a module finds a problem → it **raises** `ValueError` or `FileNotFoundError` with a readable message → `gui.py` **catches** it → a **message box** appears. The app does not crash.

---

## 5. What happens when you use the app

### Starting the app
1. `main.py` creates `App()`.
2. `App` calls `dm.load_data()`, which reads and checks `properties.csv`.
3. `fm.load_favorites()` reads `favorites.txt`.
4. The sidebar and main area are built; the city list and price slider are filled **from the data**.
5. One card is drawn per listing.

### Clicking Search
```
read the sidebar  →  dm.filter_properties()  →  (favorites only? dm.filter_favorites())
                  →  remember the filters    →  draw the cards + summary line
```

### Clicking View details
`dm.compute_property_stats()` → popup → `PhotoPanel` loads the photo with `image_handler`.

### Clicking Generate Report
Check there are results → save dialog → `fm.write_report()` → "Open it now?"

### Clicking a star
Add or remove the ID in `self.favorites` → `fm.save_favorites()` → update every star for that property.

### Clicking Import CSV
Open dialog → `dm.import_csv()` → if valid, replace the data and redraw; if not, show the error and **keep the old data**.

---

## 6. `data_manager.py`: the data

### The dataset
`properties.csv` has 8 columns: `ID, Address, City, Price, Bedrooms, Bathrooms, SqFt, ImageFileName`.
There are 20 listings in 5 cities (4 each): Miami, Orlando, Tampa, Jacksonville, Fort Lauderdale.

### Loading and checking

| Function | What it does |
|---|---|
| `load_data(path)` | Reads the CSV inside `try/except` and turns every problem into a readable error |
| `clean_data(df)` | Checks the table (columns, numbers, text, repeated IDs) and converts the column types |
| `check_rows(bad, message)` | Raises an error naming the bad CSV row numbers |
| `import_csv(path)` | Accepts only `.csv`, then uses `load_data()` |

**What gets rejected:** missing or empty file, wrong text encoding, rows with extra values, unclosed quotes, missing or repeated columns, text where a number should be, price or size of zero or less, negative IDs, bedrooms or bathrooms, decimal IDs or bedrooms (bathrooms like 2.5 are allowed), missing address or city, repeated IDs.

**Why check so much?** Since the user can import any file, bad data must be stopped before it breaks the calculations. For example, a size of 0 would cause a division by zero in price per square foot.

### Filtering (very likely to be asked)

```python
mask = pd.Series(True, index=df.index)      # start: every row is selected

if max_price is not None:
    mask &= df["Price"] <= max_price        # keep only rows that also meet this
if city and city != ALL_CITIES:
    mask &= df["City"] == city
if min_beds is not None:
    mask &= df["Bedrooms"] >= min_beds

return df[mask].reset_index(drop=True)      # rows where the mask is still True
```

`&=` means "and also". A row survives only if it meets **all** the active filters. A filter set to "Any" is `None` and is skipped. The original table is not changed.

| Function | What it does |
|---|---|
| `filter_properties(...)` | The multi-condition filter above |
| `filter_favorites(df, ids)` | Keeps rows whose ID is in the favorites (`isin`) |
| `get_cities(df)` | "All" plus each city once, in alphabetical order |

### Statistics

| Function | What it returns | Used in |
|---|---|---|
| `compute_stats(df)` | Count, average price, average $/sq ft, min and max price, average bedrooms and bathrooms | Summary line, statistics popup, report |
| `compute_city_stats(df)` | One row per city: listings, average price, average $/sq ft | Statistics popup, report |
| `compute_property_stats(df, id)` | One property compared with its city and all listings | Details popup |
| `get_by_id(df, id)` | One listing, or an error if it does not exist | `compute_property_stats` |

**`groupby` explained:** `df.groupby("City")["Price"].mean()` splits the table into one group per city and averages the price of each group. No loop needed.

**The math, with property #2 (48 Coral Way, Miami):**

| Value | Calculation | Result |
|---|---|---|
| Price per sq ft | 610,000 ÷ 2,300 | $265.22 |
| Miami average price | average of the 4 Miami listings | $519,750 |
| Compared with the city | (610,000 − 519,750) ÷ 519,750 × 100 | **17.4% above** |
| Price rank | position from cheapest to most expensive | 18 of 20 |

**Average price per sq ft** = we calculate `Price / SqFt` for **each house**, then average those values. It is not total price ÷ total square feet. Our way gives every house the same weight.

> One function exists but the interface does not use it yet: `parse_search_inputs()` (checks typed text; the app uses a price slider). Say so honestly if asked.

---

## 7. `image_handler.py`: the photos

| Function | What it does |
|---|---|
| `is_supported(path)` | Only `.jpg`, `.jpeg`, `.png` |
| `load_image(path)` | Opens a photo, fixes phone rotation, converts to RGB; rejects fake or damaged files |
| `load_property_image(name)` | Loads a listing's photo, or a placeholder if it is missing |
| `crop_to_fill(img, size)` | Fills an exact size by **cropping** the edges (cards) |
| `fit_within(img, max_size)` | Shrinks the **whole** photo to fit (details popup) |
| `make_placeholder(size)` | Grey "No photo available" image |
| `get_font(size)` | A bold font from the computer, or Pillow's default |
| `add_watermark(img, text)` | Returns a **new** photo with the text on it |
| `save_image(img, path)` | Saves as JPG or PNG |
| `suggested_filename(...)` | `house2.jpg` + `FOR SALE` → `house2_for_sale.jpg` |

### Crop vs. fit (neither one stretches the photo)

| | `crop_to_fill` | `fit_within` |
|---|---|---|
| Pillow tool | `ImageOps.fit` | `thumbnail` |
| Result | Exactly 260 × 160 | At most 420 × 300 |
| Loses part of the photo? | Yes, the edges | No |
| Why | All cards look equal | The user sees the full photo |

### How the watermark works
1. Convert the photo to **RGBA** (red, green, blue, plus transparency).
2. Start with a big font (based on the photo width) and shrink it until the text fits in 85% of the width.
3. Create a **transparent layer** of the same size.
4. Draw a half-transparent black banner and white text on that layer.
5. Merge the layer with the photo using `Image.alpha_composite()`.

The original image is not modified, and files in `images/` are never overwritten.

**Keeping watermarks:** only the text is saved in `watermarks.json`. Each time the card or the details popup shows that property, the watermark is drawn again. This survives restarting the app. Uploaded photos are temporary. **Reset** removes the saved watermark (after an upload, it returns to the listing's photo).

---

## 8. `file_manager.py`: the files

| Function | What it does |
|---|---|
| `ensure_output_dir()` | Creates `output/` if needed |
| `check_extension(path, ext)` | Rejects the wrong file type |
| `write_text_file(path, text)` | Shared writer; turns "file is open in Excel" into a readable error |
| `export_results_csv(df, path)` | Saves the current results with the same 8 columns |
| `describe_filters(filters)` | Turns the search filters into readable lines |
| `build_report_text(df, ...)` | Builds the report text |
| `write_report(df, path, ...)` | Builds and saves the report |
| `load_favorites()` / `save_favorites()` | Read and write `favorites.txt` |
| `load_watermarks()` / `save_watermarks()` | Read and write `watermarks.json` (property ID → text) |

**The report contains:** date, filters used, summary statistics, average price by city, and every listing (favorites marked ★).

**Details worth mentioning:**
- `with open(...) as file:` closes the file automatically, even if an error happens.
- The CSV is saved as `utf-8-sig`, so Excel shows accented letters correctly.
- `favorites.txt` is one ID per line. A missing file means "no favorites"; damaged lines are skipped.

---

## 9. `gui.py` and `main.py`: the window

### `main.py`
```python
from gui import App

def main():
    app = App()       # build the window
    app.mainloop()    # keep it open and wait for clicks
```
`if __name__ == "__main__":` means "run this only when this file is executed directly, not when it is imported".

### `gui.py` has two classes and two helper functions
- **`PhotoPanel`**: the photo area and its tools inside the details popup.
- **`App`**: the main window.
- **`make_card()`** and **`add_stat_rows()`**: small functions that build the rounded frames and the 'label ... value' tables, so the cards and both popups do not repeat that code.

At the top are **constants** (fonts, colors, sizes), so the look is changed in one place.

### Layout
- `pack` stacks widgets one under another (the sidebar).
- `grid` places widgets in rows and columns (main area and the 3 cards per row). Card position: `row = index // 3`, `column = index % 3`.

### Main methods of `App`

| Group | Methods | Job |
|---|---|---|
| Startup | `__init__`, `maximize_window`, `load_properties` | Load data, build the window |
| Layout | `build_sidebar`, `add_filter_menu`, `add_sidebar_button`, `build_main_area`, `refresh_filter_options` | Create widgets and fill the filters |
| Search | `on_search_click`, `on_reset_click`, `menu_to_number` | Read filters ("5+" → 5, "Any" → no filter) |
| Cards | `display_properties`, `clear_results`, `create_property_card`, `update_stats`, `get_card_image` | Draw results |
| Watermarks | `set_watermark` | Saves a property's watermark and refreshes its card |
| Popups | `create_popup`, `show_popup`, `show_property_popup`, `show_overall_stats_popup` | Statistics windows |
| Favorites | `toggle_favorite`, `create_favorite_button`, `style_favorite_button`, `update_favorites_switch_label` | Stars |
| Files | `on_import_csv_click`, `ask_export_path`, `on_export_csv_click`, `on_generate_report_click`, `open_file` | Dialogs and messages |

### Important variables

| Variable | Holds |
|---|---|
| `self.df` | All loaded listings |
| `self.current_results` | What is on screen now (used by statistics and exports) |
| `self.current_filters` | The last search's filters (for the report) |
| `self.favorites` | Set of favorite IDs |
| `self.favorite_buttons` | Which star buttons show each ID, so they stay in sync |
| `self.watermarks` | Watermark text for each property ID |
| `self.card_photos` | The photo on each card, to update its watermark immediately |
| `self.image_cache` | Card photos already loaded, so searches are fast |

### Four lines you should be able to explain

**1. Each button remembers its own property**
```python
command=lambda pid=row["ID"]: self.show_property_popup(pid)
```
`pid=row["ID"]` stores the ID when the button is created. Without it, every button would use the last ID of the loop.

**2. Maximize after the window exists**
```python
self.after(0, self.maximize_window)
```
CustomTkinter sets the size right after creating the window, so we maximize just after that.

**3. Keep a reference to the image**
```python
self.preview_image = ctk.CTkImage(...)
```
If the image is not stored, Python can delete it and the label shows nothing.

**4. Cancel in a file dialog**
```python
if not path:
    return
```
The dialog returns an empty value when the user presses Cancel, so nothing happens.

### The three photo variables in `PhotoPanel`

| Variable | Meaning |
|---|---|
| `original_image` | The listing's photo (for **Reset**) |
| `base_image` | Photo without watermark (original or uploaded) |
| `current_image` | What is shown and saved |

The watermark is always applied to `base_image`, so a second watermark **replaces** the first.

---

## 10. Presentation script and live demo

Suggested split: about 4 minutes each. Both should be able to answer any question, since the presentation grade is individual.

| # | Speaker | Topic | What to say |
|---|---|---|---|
| 1 | Fernando | Introduction | "Searching listings in a spreadsheet is slow and hard to picture. Our app puts search, statistics and photos in one window." |
| 2 | Fernando | Architecture | Show the diagram in section 4: one job per module; errors are raised by modules and shown by the GUI |
| 3 | Fernando | Data | Boolean mask filtering and `groupby` |
| 4 | Diedrick | Interface demo | Cards, filters, statistics, details |
| 5 | Diedrick | Photos | Upload, watermark, save; crop vs. fit |
| 6 | Diedrick | Files | Export, report, favorites, import |
| 7 | Both | Close | Error handling, testing, limitations, questions |

### Live demo (practice it twice)

| Step | Do this | You should see |
|---|---|---|
| 1 | Open the app | 20 properties · avg price $415,500 · avg $217/sq ft |
| 2 | City **Miami**, price about **$650,000**, bedrooms **3** → **Search** | 2 cards (#1 and #2) · avg $517,500 |
| 3 | **View statistics** | Summary and the city table for those results |
| 4 | **View details** on 48 Coral Way | $265.22/sq ft · 17.4% above Miami average · rank 18 of 20 |
| 5 | Watermark **FOR SALE** → **Save image** | Banner on the photo; file saved |
| 6 | **Upload Photo** and choose a `.txt` file ("All files") | Error message, app keeps working |
| 7 | Click **Add to favorites**, close the popup | Gold star on the card |
| 8 | **Generate Report** → open it | Filters, statistics, listings, ★ FAVORITE |
| 9 | **Reset filters** → pick bedrooms **5+** and the lowest price → **Search** | "No properties match your criteria" |
| 10 | Close and reopen the app | The favorite is still there |
| 11 | *(Optional)* **Import CSV** with a broken file | Clear error; data stays |

**Before presenting:** prepare a `.txt` file and a broken CSV, remove old stars, and test on the computer you will use.

---

## 11. Questions the instructor may ask

| Question | Short answer |
|---|---|
| Why several files instead of one? | Each has one job, so it is easier to read, test, fix, and divide the work. |
| Why CustomTkinter? | It is built on Tkinter, easy to learn, looks modern, and works with native file dialogs. |
| Why pandas? | It reads the CSV in one line, filters with masks, and calculates statistics without hand-written loops. |
| How do several filters work together? | We start with all rows `True` and combine each condition with `&=`. |
| How is the average by city calculated? | `groupby("City")` and `mean()`. |
| How do you avoid distorted photos? | `ImageOps.fit` crops; `thumbnail` shrinks keeping proportions. |
| How does the watermark work? | A transparent layer with a banner and text, merged with `alpha_composite`. |
| What if the CSV is missing or broken? | `load_data` raises a readable error; the GUI shows a message box and stays open. |
| Why catch `FileNotFoundError` before `OSError`? | `FileNotFoundError` is a more specific kind of `OSError`; the specific one must come first. |
| Why raise errors instead of showing them in the module? | The data layer should not depend on the interface. |
| How are watermarks kept? | The text is saved per property in `watermarks.json` and drawn again over the original photo. |
| How do favorites persist? | They are written to `favorites.txt` on every click and read at startup. |
| Why a set for favorites? | No duplicates, and checking if an ID is inside is simple and fast. |
| What happens if the user cancels a dialog? | The path is empty, so the function returns. |
| Why cache images? | So each photo is read once and searching is fast. |
| What if a search finds nothing? | A message replaces the cards; statistics and exports show a notice. |
| How did you test it? | An automated script ran tests T1–T18 on the real app with simulated dialogs; results are in the README. |
| Why are T5 and T6 "N/A"? | The price is a slider, so it cannot be empty or contain text. The validation function exists for a future text box. |
| What would you improve? | Sorting, a responsive number of columns, saving preferences, charts, a database. |

---

## 12. Study plan and cheat sheet

### Study plan (about 2–3 hours)

| Time | Task |
|---|---|
| 20 min | Sections 1–5, with the app open |
| 40 min | Section 6 next to `data_manager.py` |
| 20 min | Section 7 next to `image_handler.py` |
| 15 min | Section 8 next to `file_manager.py` |
| 40 min | Section 9 next to `gui.py`: follow **Search** from the button to the cards |
| 30 min | Practice the demo (section 10) and answer section 11 out loud |

**Self-check:** can you explain, without looking, (1) the architecture, (2) the filter, (3) crop vs. fit, (4) how an error reaches the screen, (5) how favorites survive a restart?

**Practice by changing something small:** change `CARD_COLUMNS` to 4 in `gui.py`, or add a text to `WATERMARK_PRESETS` in `image_handler.py`. Run the app, then undo it.

### One-page cheat sheet

- **Goal:** browse, filter, analyze, and export property listings.
- **Modules:** `gui` (window) · `data_manager` (pandas) · `image_handler` (Pillow) · `file_manager` (files) · `main` (start).
- **Filter:** boolean mask combined with `&=`.
- **By city:** `groupby("City").mean()`.
- **Photos:** `fit` crops (cards), `thumbnail` shrinks (popup).
- **Watermark:** transparent layer + `alpha_composite`.
- **Errors:** module raises → GUI catches → message box.
- **Persistence:** `favorites.txt`.
- **Data:** 20 listings, 8 columns, 5 cities.

---

## 13. Requirements, testing, limitations, and pending work

### Assignment requirements

| Requirement | Status | Where |
|---|---|---|
| Inputs: price, city, bedrooms | ✅ plus bathrooms and favorites | Sidebar |
| Results table or list view | ✅ as cards | Main area |
| Image display pane | ✅ | **View details** popup |
| Search, Upload Photo, Generate Report buttons | ✅ | Sidebar and popup |
| Messages for invalid input and missing files | ✅ | Message boxes |
| Load the CSV with pandas at startup | ✅ | `load_data` |
| Dynamic filtering | ✅ | `filter_properties` |
| Statistics (total, $/sq ft, by city) | ✅ | `compute_stats`, `compute_city_stats` |
| Resize without distortion | ✅ | `crop_to_fill`, `fit_within` |
| Watermark and save | ✅ | `add_watermark`, `save_image` |
| File dialogs | ✅ | Open and save dialogs |
| Export CSV or report | ✅ both | `file_manager` |
| Favorites saved between runs | ✅ | `favorites.txt` |
| 15–20 listings and photos | ✅ 20 | `properties.csv`, `images/` |
| Report: architecture, setup, design choices | ✅ | `README.md` |
| Report: test matrix | ✅ filled from automated runs | `README.md` |
| Report: user guide **with screenshots** | ✅ 6 screenshots in `screenshots/` | `README.md` |

### Testing
The automated run on November 29 passed **52 of 52 checks** (README tests T1–T18), with file dialogs and message boxes simulated. T5 and T6 only apply to the validation function.

### Known limitations
- At the minimum window size, **Generate Report** and **Export CSV** are cut off. Use the maximized window.
- The card grid always has 3 columns.
- An uploaded photo does not replace the card's photo.
- An imported CSV lasts until the app closes. Its photos are looked up in `images/`.
- Favorites are saved by ID, so another file with the same IDs shows the same stars.
- Moving the slider from code does not always update its price label; dragging works.

### Pending before submitting
- [ ] Fill in **Team & Contributions** in the README with each person's real work
- [ ] Fill in the **Lab Template Analysis** and remove the ✏️ notes
- [ ] Run the test matrix steps by hand
- [ ] Ask whether cards count as the "table or list view"
- [ ] Test the app on both computers
- [ ] Commit and push the final version
