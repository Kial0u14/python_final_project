# 🏠 Interactive Real Estate & Property Explorer

**Keiser University — Python Programming, Fall 2026 · Final Project**

**Authors:** Fernando Arguello · Diedrick Gadea
**Instructor:** Miss Tania Castro
**Submission date:** December 2, 2026


## 🧭 Overview

The **Interactive Real Estate & Property Explorer** is a desktop application that helps users browse, filter, and analyze property listings. It loads a master dataset of properties, lets the user search by price, city, and number of bedrooms, shows a photo of each selected property, and can produce inspection reports and search exports.

The project brings together four core areas of Python programming:

| Area | Library | What it does in the app |
|---|---|---|
| Graphical User Interface | `customtkinter` | Sidebar filters, property cards, image pane, buttons, message boxes |
| Data Analysis | `pandas` | Loads `properties.csv`, filters on multiple conditions at once, computes statistics |
| Image Processing | `Pillow (PIL)` | Loads and resizes property photos without distortion, adds watermarks, saves edited images |
| File I/O & Persistence | `filedialog`, `os`, text files | Open/save dialogs, CSV/TXT report export, favorites saved in `favorites.txt` |

### Problem it solves
Looking through property listings in a plain spreadsheet is slow and hard to picture. This app puts searching, statistics, and photos in one window, so a buyer, agent, or inspector can narrow the options quickly and save what matters.

---

## ✨ Features

> **Status legend:** ✅ implemented · 🚧 planned (not built yet)

### 🔎 Search & Filtering
- ✅ **Max price** slider; its range runs from the cheapest to the most expensive listing in the CSV
- ✅ **City** dropdown, filled in automatically from the dataset (plus "All")
- ✅ **Minimum bedrooms** and **minimum bathrooms** selectors ("Any", 1–4, "5+")
- ✅ All filters are applied **together** (multi-condition pandas query)
- ✅ **Favorites only** switch shows only the starred properties (combined with the other filters); its label shows how many favorites you have
- ✅ **Reset filters** button brings back every listing (and turns **Favorites only** off)
- ✅ Results appear as **property cards** (photo, price, address, city, bd/ba/sq ft) in a scrollable grid

### 📊 Analytics
For the current filtered results, the summary line under the title shows:
- ✅ Total listings found
- ✅ Average price
- ✅ Average price per square foot

✅ **View statistics** (sidebar, "Analytics & Export") opens a popup for the listings currently shown with:
- Total listings, average price, average price per sq ft, lowest / highest price, average bedrooms / bathrooms
- An **Average price by city** table (listings, average price, and average $/sq ft per city)

✅ **View details** (on every card) opens a popup for that one property with:
- Its photo (whole photo, scaled to fit with `thumbnail()`), price, address, and city
- Bedrooms, bathrooms, size, and price per sq ft
- The average price and average $/sq ft in its city, how far it is above or below the city average (red = above, green = below), and its price rank among all listings

### 🖼️ Photo Viewer & Editing
- ✅ Every card shows its listing's photo, cropped to the same size **without stretching** (`ImageOps.fit`)
- ✅ Placeholder "No photo available" image when a photo is missing
- ✅ The **View details** popup shows the selected listing's whole photo, scaled to fit without distortion
- ✅ The photo area of the **View details** popup is the app's **image pane**, with these tools under it:
  - ✅ **Upload Photo**: choose any local `.jpg` / `.jpeg` / `.png` through a native file dialog; it is shown scaled to fit without distortion
  - ✅ **Watermark**: stamps a preset (`INSPECTED`, `FOR SALE`, `SOLD`, `UNDER CONTRACT`) or any typed text onto the photo, on a semi-transparent banner. Applying it again replaces the previous watermark.
  - ✅ **Save image**: saves the edited photo through a native save dialog (suggested folder `output/`, suggested name like `house2_for_sale.jpg`)
  - ✅ **Reset**: on an uploaded photo, goes back to the listing's photo; on the listing's photo, removes its watermark
- ✅ A watermark applied to a listing's photo is **kept**: it shows on the card and in **View details**, also after restarting the app (saved in `watermarks.json`).
- Uploaded photos are temporary, and the files in `images/` are never overwritten.

### 📥 Import CSV
- ✅ **Import CSV** (top right of the window) loads any `.csv` with the same 8 columns through a native file dialog. The cards, city list, price slider, statistics and exports then use the imported data.
- ✅ An invalid or corrupted file shows an error and the current data stays loaded.
- Photos for imported listings are looked up in `images/` by `ImageFileName`; missing ones show the placeholder.
- The import lasts until the app is closed; the next start loads `properties.csv` again.

### 💾 Export & Persistence
Both buttons are in the sidebar under **Analytics & Export** and use the listings currently shown:
- ✅ **Export CSV**: saves the current results as a CSV with the same columns as `properties.csv` (suggested: `output/search_results.csv`). The exported file can be loaded back by the app.
- ✅ **Generate Report**: saves a formatted `inspection_report.txt` (suggested folder `output/`) with the date, the filters used, the summary statistics, the average price by city table, and the details of every listing. After saving, the app offers to open it.
- ✅ **Favorites**: click the ☆ star on a card (or **Add to favorites** in the **View details** popup) to mark a property; click it again to remove it. Favorites are saved to `favorites.txt` on every click and loaded again the next time the app starts, so they show a gold ★.
- ✅ Favorites are marked with "★ FAVORITE" in the inspection report.

### ⚠️ Error Handling
- ✅ Message box for a missing or corrupted CSV (empty file, missing columns, rows with extra values, unclosed quotes, wrong text encoding, non-numeric values, price or size of zero or less, negative IDs/bedrooms/bathrooms, decimal IDs/bedrooms, missing address/city, repeated IDs); the app keeps running
- ✅ "No properties match your criteria" message when a search finds nothing
- ✅ Placeholder image when a property photo is missing or unreadable
- ✅ `data_manager.parse_search_inputs()` validates typed price/bedroom text (ready for when a text entry is added)
- ✅ Rejecting unsupported or damaged image files on upload (e.g. `.txt`, `.pdf`, or a renamed non-image file)
- ✅ Cancelling an open/save dialog does nothing (no error)
- ✅ Warning when the watermark text is empty
- ✅ Export/report with zero results shows a message instead of an empty file
- ✅ Saving over a file that is open in another program (e.g. Excel) shows an error instead of crashing

---

## 🛠️ Tech Stack

- **Python** 3.10+
- **customtkinter**: modern-looking wrapper around Tkinter
- **pandas**: data loading, filtering, and aggregation
- **Pillow**: image loading, resizing, and drawing
- **Standard library**: `tkinter.filedialog`, `tkinter.messagebox`, `os`

---

## 📁 Project Structure

Current files (🚧 = planned, not created yet):

```
python_final_project/
│
├── main.py                 # Entry point: creates gui.App and starts the window
├── gui.py                  # GUI layout, widgets, event handlers, property cards
├── data_manager.py         # pandas loading, validation, filtering, statistics (overall, by city, per property)
├── properties.csv          # Master dataset (20 mock listings)
│
├── images/                 # Property photos, named house1.jpg … house20.jpg
│   ├── house1.jpg          # Photo for the listing with ID 1
│   ├── house2.jpg
│   └── ...
│
├── image_handler.py        # Pillow loading, resizing, placeholder, watermarking, saving
├── file_manager.py         # CSV export, inspection report (.txt), favorites load/save
├── output/                 # Suggested folder for search_results.csv, inspection_report.txt, edited photos
├── favorites.txt           # Favorite property IDs, one per line (created on the first ★ click)
├── watermarks.json         # Watermark kept for each property (created on the first watermark)
├── screenshots/            # Screenshots used in the User Guide
├── requirements.txt        # pandas, pillow, customtkinter
├── .gitignore              # Keeps generated files out of git
├── SUMMARY.md              # Team notes: changes made, code guide, pending work
└── README.md
```

> `.venv/` (local virtual environment) and `__pycache__/` are also in the folder but are not part of the source code.

---

## 🏗️ Software Architecture

The app is split into separate modules, each with one job. The GUI layer **never** handles data or images directly; it calls `data_manager` (pandas), `image_handler` (Pillow), and `file_manager` (CSV / TXT files). The GUI only opens the file dialogs and shows messages.

```
          ┌──────────────────────┐
          │       main.py        │
          │   (starts the app)   │
          └──────────┬───────────┘
                     │
          ┌──────────▼───────────┐
          │        gui.py        │◄──── User input (filters, clicks)
          │  Widgets & events    │────► Display (table, stats, image)
          └───┬──────┬───────┬───┘
              │      │       │
   ┌──────────▼┐ ┌───▼──────┐ ┌▼──────────────┐
   │data_manager│ │image_    │ │ file_manager  │
   │  (pandas)  │ │handler   │ │ (I/O,         │
   │            │ │ (Pillow) │ │  CSV, TXT)    │
   └─────┬──────┘ └────┬─────┘ └──────┬────────┘
         │             │              │
   properties.csv   images/     output/, favorites.txt
```

### Data Flow
1. ✅ **Startup:** `main.py` creates `gui.App` → the window opens maximized → `data_manager.load_data()` loads `properties.csv` into a DataFrame → the city dropdown and price slider are filled from the data → `file_manager.load_favorites()` reads `favorites.txt` → every listing is shown as a card, with a gold ★ on favorites.
2. ✅ **Search:** User sets the sidebar filters → clicks **Search** → `on_search_click()` reads them ("Any" → no filter, "5+" → 5) → `data_manager.filter_properties()` returns a filtered DataFrame → `display_properties()` draws the cards and `update_stats()` fills the summary line from `compute_stats()`.
3. ✅ **Reset:** **Reset filters** sets every filter back to its default and shows all listings again.
4. ✅ **Property details:** User clicks **View details** on a card → `data_manager.compute_property_stats()` compares that listing with its city and the whole dataset → a popup shows its photo and statistics.
5. ✅ **Overall statistics:** User clicks **View statistics** → `data_manager.compute_stats()` and `compute_city_stats()` summarize the listings currently shown → a popup shows the summary and the average price by city.
6. ✅ **Image pane:** the details popup's `PhotoPanel` reads the listing's `ImageFileName` → `image_handler.load_property_image()` opens it (or a placeholder) → `fit_within()` scales it to the pane.
7. ✅ **Edit photo:** **Upload Photo** → `filedialog.askopenfilename` → `image_handler.load_image()` validates and opens it. **Watermark** → `image_handler.add_watermark()` draws the banner. **Save image** → `filedialog.asksaveasfilename` → `image_handler.save_image()`.
8. ✅ **Export:** User clicks **Export CSV** / **Generate Report** → `filedialog.asksaveasfilename` (suggests `output/`) → `file_manager.export_results_csv()` / `write_report()` writes the current results (the report also includes the filters of the last search).
9. ✅ **Favorites:** User clicks a ☆ → `toggle_favorite()` adds/removes the ID → `file_manager.save_favorites()` writes `favorites.txt` right away (so nothing is lost when the app closes) → every star showing that property is updated. **Favorites only** + **Search** → `data_manager.filter_favorites()` keeps only those IDs.

10. ✅ **Import:** **Import CSV** → `filedialog.askopenfilename` → `data_manager.import_csv()` validates the file and returns a DataFrame → `refresh_filter_options()` refills the city list and slider → every imported listing is shown. On an error, the previous data is kept.

### Pseudocode (Search)
```
ON search_button_click:
    IF no data was loaded:
        show error "No property data is loaded"
        STOP

    city       ← read city dropdown
    max_price  ← read price slider
    min_beds   ← read bedrooms menu   ("Any" → no filter, "5+" → 5)
    min_baths  ← read bathrooms menu  ("Any" → no filter, "5+" → 5)

    results ← df WHERE Price <= max_price
                 AND (city == "All" OR City == city)
                 AND Bedrooms  >= min_beds   (if set)
                 AND Bathrooms >= min_baths  (if set)

    clear the old cards
    update stats (count, avg price, avg $/sqft)
    IF results is empty:
        show "No properties match your criteria"
    ELSE:
        draw one card per listing (3 per row)
```

### Lab Template Analysis
> ✏️ *Fill in using your Problem Analysis deliverable.*

| Element | Description |
|---|---|
| **Problem** | Users need a fast, visual way to search and compare property listings. |
| **Inputs** | `properties.csv`, user filters (max price, city, min bedrooms, min bathrooms), image files, watermark text |
| **Known facts** | Every listing has an ID, Address, City, Price, Bedrooms, Bathrooms, SqFt, ImageFileName |
| **Outputs** | Filtered property cards, summary statistics, displayed/edited photos, CSV export, `inspection_report.txt`, saved favorites |
| **Process** | Load → validate input → filter → aggregate → display → export/persist |

---

## ⚙️ Setup & Installation

### 1. Requirements
- Python **3.10 or newer** ([download](https://www.python.org/downloads/))

### 2. Get the project
```bash
git clone https://github.com/Kial0u14/python_final_project.git
cd python_final_project
```
*(Or download and unzip the project folder.)*

### 3. (Optional) Create a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```
This installs `pandas`, `pillow` and `customtkinter`.

### 5. Run the app
```bash
python main.py
```
The window opens **maximized** (full screen with the normal title bar). Use the window's restore button to make it smaller; the minimum size is 950 × 600.

> On Windows, if `python` says `No module named 'pandas'`, you are using a different Python than the one you installed the libraries into. Activate `.venv` first, or run `py main.py`.

---

## 📖 User Guide

### Step 1: Launch the app
Run `python main.py`. The window opens maximized, the property dataset loads automatically, and every listing appears as a card.

![Main window](screenshots/01_main_window.png)

### Step 2: Search for properties
1. Choose a **city** from the dropdown (or "All").
2. Drag the **Max price** slider.
3. Set the **minimum bedrooms** and **minimum bathrooms** (or leave "Any").
4. Click **Search**. The cards update to show only the matching houses.
5. Click **Reset filters** to see every listing again.

![Search results](screenshots/02_search.png)

### Step 3: Review the statistics
- The line under the title updates with the number of listings, the average price, and the average price per sq ft.
- Click **View statistics** in the sidebar for the full summary of the listings currently shown, including the **average price by city** table. Press **Close** or `Esc` to close it.

![Statistics](screenshots/03_stats.png)

### Step 4: View a property's details
Click **View details** on any card. A popup shows the property's photo (scaled to fit) and its statistics: price per sq ft, how it compares to its city's average, and its price rank. Press **Close** or `Esc` to close it.

![Photo viewer](screenshots/04_photo.png)

### Step 5: Upload or watermark a photo
In the **View details** popup, under the photo:
1. *(Optional)* Click **Upload Photo** and choose a `.jpg` / `.jpeg` / `.png` from your computer. Other file types show an error and the photo stays the same.
2. Pick a watermark from the list (`INSPECTED`, `FOR SALE`, `SOLD`, `UNDER CONTRACT`) or type your own text, then click **Watermark**.
3. Click **Save image**, choose where to save it (the `output/` folder is suggested), and click **Save**. A message confirms where the file was saved.
4. A watermark on the listing's own photo stays on its card and details, even after closing the app.
5. Click **Reset** to remove it (or, after an upload, to return to the listing's photo).

![Watermark](screenshots/05_watermark.png)

### Step 6: Save favorites
1. Click the ☆ star next to **View details** on a card (or **Add to favorites** in the details popup). It turns into a gold ★.
2. Click it again to remove the favorite.
3. Turn on **Favorites only** in the sidebar and click **Search** to see only your favorites (the other filters still apply).
4. Close and reopen the app: your favorites are still marked. They are stored in `favorites.txt` in the project folder.

### Step 7: Import another CSV
1. Click **Import CSV** (top right) and choose a `.csv` file with the same columns as `properties.csv`.
2. A message confirms how many listings were imported, and the cards and filters update.
3. If the file is invalid, an error explains why and the current listings stay on screen.
4. To go back to the original data, import `properties.csv` again or restart the app.

### Step 8: Export results
Run a search first (or use all listings), then in the sidebar under **Analytics & Export**:
- Click **Export CSV**, choose where to save it (`output/search_results.csv` is suggested), and click **Save**. A message tells you how many listings were exported.
- Click **Generate Report**, choose where to save it (`output/inspection_report.txt` is suggested), and click **Save**. Click **Yes** to open the report.
- Press **Cancel** in either dialog to go back without saving anything.

![Report](screenshots/06_report.png)

---

## 🗂️ Dataset Format

`properties.csv` (in the project's root folder) holds 20 mock listings in Miami, Orlando, Tampa, Jacksonville, and Fort Lauderdale, with these columns:

| Column | Type | Example |
|---|---|---|
| `ID` | int | `1` |
| `Address` | str | `120 Palm Grove Ave` |
| `City` | str | `Miami` |
| `Price` | float | `425000` |
| `Bedrooms` | int | `3` |
| `Bathrooms` | float | `2` |
| `SqFt` | int | `1650` |
| `ImageFileName` | str | `house1.jpg` |

**Sample rows:**
```csv
ID,Address,City,Price,Bedrooms,Bathrooms,SqFt,ImageFileName
1,120 Palm Grove Ave,Miami,425000,3,2,1650,house1.jpg
2,48 Coral Way,Miami,610000,4,3,2300,house2.jpg
3,905 Bayshore Dr,Miami,289000,2,2,1100,house3.jpg
```

### 🖼️ Image naming convention
The app assumes that the `ImageFileName` values in the CSV follow the pattern
**`house1.jpg`, `house2.jpg`, `house3.jpg`, …**, where the number matches the listing's `ID`,
and that each of those files exists inside the `images/` folder with **exactly the same name**.

- Use lowercase `house`, no leading zeros (`house1.jpg`, not `house01.jpg`), and the `.jpg` extension.
- The name in the CSV and the file on disk must match exactly. Windows ignores upper/lower case, but macOS and Linux do not, so `House1.jpeg` would not be found on those systems.
- If a listing's image file is missing, the app shows a placeholder image instead of crashing.
- To add a new property, add a row with the next `ID` (e.g. `21`) and put its photo in `images/` as `house21.jpg`.

---

## 🧠 Technical Design Decisions

> ✏️ *Adjust so the reasons match what you actually built.*

### GUI library: CustomTkinter
- Built on Tkinter (included with Python), so it is easy to learn and has no complicated setup.
- Looks modern out of the box (dark/light mode, rounded widgets) with little extra styling work.
- Works with the standard `filedialog` and `messagebox`, which the project requires.
- *Alternatives considered:* PyQt (powerful but heavier and more complex), plain Tkinter (looks dated).

### Data parsing: pandas
- `pd.read_csv()` loads the dataset in a single call; `clean_data()` then validates it and converts the column types. The same checks protect the startup file and imported files.
- Boolean masks make multi-condition filtering short and easy to read.
- `groupby()` and `mean()` handle the statistics (such as average price by city) without hand-written loops.

### Image handling: Pillow
- ✅ Card photos use `ImageOps.fit()`, which crops each photo to the same 260 × 160 size **without stretching**. The source photos have different shapes, so this keeps every card the same size.
- ✅ Each photo is loaded once and kept in a cache, so repeated searches stay fast.
- ✅ The image pane uses `Image.thumbnail()` (in `fit_within()`), which shrinks the **whole** photo to fit 420 × 300 while keeping its aspect ratio, so nothing is cropped or stretched.
- ✅ The watermark is drawn on a transparent layer with `ImageDraw` + `ImageFont` (a semi-transparent black banner with white text) and merged with `Image.alpha_composite()`. The font size depends on the photo's width and shrinks until the text fits, so short and long texts both look right.
- ✅ The watermark is always applied to the un-watermarked photo, so clicking **Watermark** again replaces it instead of stacking.
- ✅ Only the watermark **text** is saved (`watermarks.json`, one entry per property ID); it is drawn again when the photo is shown, so the original photo is never modified.
- ✅ Edits are made on the full-size photo, so the saved file keeps its original resolution.
- ✅ `ImageOps.exif_transpose()` rotates phone photos correctly when they are uploaded.
- ✅ `ImageDraw` draws the placeholder image for missing photos.
- `CTkImage` turns a PIL image into something the GUI can display.

### Error-handling strategy
- **Validate before processing:** `load_data()` checks the columns and numeric values before any filtering; the sidebar uses a slider and option menus, so the user cannot type invalid values.
- **Modules raise, the GUI shows:** `data_manager`, `image_handler`, and `file_manager` raise `FileNotFoundError` / `ValueError` with a readable message, and `gui.py` catches it and shows it in a `messagebox`.
- **`try` / `except`** around file operations (`FileNotFoundError`, `pd.errors.EmptyDataError`, `pd.errors.ParserError`, `PIL.UnidentifiedImageError` / `OSError` for images, `PermissionError` / `OSError` when saving files).
- **Fail gracefully:** errors show a message box instead of crashing; a missing photo shows a placeholder.

### Export formats: CSV + TXT
- The CSV export uses the same columns as `properties.csv`, so it opens in Excel and can be loaded back by the app. It is saved as UTF-8 with a BOM so Excel shows accented city names correctly.
- The report is plain text with fixed-width columns (78 characters per line), so it is readable in any text editor and prints cleanly.
- The report records the filters of the last **Search**, so it is clear which criteria produced the listed properties.

### Persistence: favorites.txt
- `favorites.txt` stores one property ID per line, which keeps it simple and readable by a person. The PDF allows `favorites.txt` **or** `config.json`; a plain list of IDs needs no JSON structure.
- The file is saved on **every** star click instead of only when the app closes, so favorites are not lost if the app is closed unexpectedly.
- A missing file means "no favorites yet", and lines that are not numbers are skipped, so a hand-edited or damaged file never stops the app from starting.

### Window: opens maximized
- The window opens maximized (`state("zoomed")`) so the card grid has as much room as possible, while keeping the title bar so the user can still minimize, restore, or close it.

### Modular design
- Each module has one responsibility (GUI, data, images, files), so code is easier to test, debug, and divide between team members.
- All colors and fonts in `gui.py` are constants at the top of the file, so the look can be changed in one place.

---

## ✅ Test & Verification Matrix

> Observed on 2026-11-29 (Windows 11, Python 3.14) with a script that drives the real app. File dialogs and message boxes were **simulated** by the script.

| # | Test Case | Steps | Expected Output | Observed Output | Result |
|---|---|---|---|---|---|
| T1 | Load valid CSV | Start the app with a correct `properties.csv` | All listings load; city dropdown fills in | All 20 listings shown; city list filled from the CSV | Pass |
| T2 | Missing CSV file | Rename/remove `properties.csv`, start the app | Error message box; app does not crash | Error box shown; app stayed open (missing file simulated by pointing the loader to a wrong path) | Pass |
| T3 | Invalid / corrupted CSV | Use a CSV with missing columns or bad data | Error message explaining the problem | 17 invalid files (empty, missing columns, extra values, unclosed quote, binary, repeated ID, etc.) all rejected with an error message | Pass |
| T4 | Valid multi-filter search | City = Miami, Max price 650000, Min beds 3 | Only matching rows shown; stats update | Listings #1 and #2 shown; avg price $517,500. 720 filter combinations matched a manual calculation | Pass |
| T5 | Search with empty fields | Leave price empty, click Search *(only applies if a price text entry is added; the slider cannot be empty)* | Warning: "Please enter a valid price" | Cannot happen in the app (slider). `parse_search_inputs()` returns "Please enter a valid price." | N/A |
| T6 | Non-numeric input | Type `abc` in price *(same note as T5)* | Validation error message | Cannot happen in the app (slider). `parse_search_inputs()` rejects `abc` | N/A |
| T7 | Zero results | Lowest max price + Min beds 5+ | "No properties match your criteria"; cards cleared | "No properties match your criteria" shown; cards cleared | Pass |
| T8 | Statistics accuracy | Compare app stats with a manual calculation | Values match | 20 listings, avg price $415,500, avg $217.39/sq ft; matches manual calculation, including by city | Pass |
| T9 | Display photo | Look at the cards; click **View details** | Correct photo shown, not distorted | 452 × 678 photo shown as 200 × 300 (same proportions) | Pass |
| T10 | Missing image file | Remove a photo from `images/` and start the app | Placeholder image / warning | Listing with a missing photo shows the placeholder (tested with an imported CSV) | Pass |
| T11 | Upload supported image | **View details** → **Upload Photo** → choose a `.jpg` / `.png` | Image displayed and scaled | `.jpg` and `.png` uploaded and displayed | Pass |
| T12 | Upload unsupported format | **Upload Photo** → choose "All files" → pick a `.txt` or `.pdf` | Error: unsupported format | `.txt`, `.pdf` and a fake `.jpg` rejected with an error; photo unchanged | Pass |
| T13 | Apply watermark & save | Pick "INSPECTED" → **Watermark** → **Save image** | Saved file shows the watermark | Watermarked file saved at the original resolution | Pass |
| T14 | Export CSV | Search (e.g. Miami, 3+ bedrooms) → **Export CSV** → choose a location | CSV contains the filtered rows | CSV contained exactly listings #1 and #2 | Pass |
| T15 | Generate report | **Generate Report** → choose a location | `inspection_report.txt` created with filters, statistics, city table, and listings | Report contained filters, statistics, city table and listings | Pass |
| T16 | Cancel file dialog | Click **Upload Photo**, **Save image**, **Export CSV**, or **Generate Report** and press Cancel | Nothing happens; no error | No file written, no message, no error | Pass |
| T17 | Favorites persistence | Click ☆ on a card, close and reopen the app | The star is still gold; **Favorites only** shows it | Favorite still marked after restart and shown by Favorites only | Pass |
| T18 | Import CSV | Click **Import CSV**; choose a valid file, then a corrupted one | Valid file replaces the data; corrupted file shows an error and keeps the data | Cards, city list, slider, search and report used the imported data; bad files showed an error and kept the data | Pass |

---

## 🚧 Known Limitations & Future Work

- Dataset is mock data stored locally; there is no live listing API.
- Searching by address or keyword is not supported yet.
- The card grid always uses 3 columns, whatever the window width.
- At the minimum window size (950 × 600) the **Generate Report** and **Export CSV** buttons are cut off; use the maximized window.
- Favorites are saved by ID, so an imported file that reuses the same IDs shows the same stars.
- An uploaded photo is only used in the popup; it does not replace the listing's photo on its card.
- Watermarks are saved by ID, so an imported file that reuses the same IDs shows the same watermarks.
- Exports always use the listings currently shown; there is no way to pick individual listings yet.
- User preferences (e.g. last filters used) are not saved yet; `config.json` could be added for that.
- **Possible improvements:**
  - Map view showing property locations
  - Price-distribution charts with `matplotlib`
  - Several photos per property (gallery)
  - Database storage (SQLite) instead of CSV

---

## 👥 Team & Contributions

| Member | Responsibilities |
|---|---|
| Fernando Arguello | Data layer (pandas), image processing (Pillow), file management (export, report, favorites, import), software architecture, documentation (README), and testing |
| Diedrick Gadea | Graphical interface (layout and design of the window), selection of the property images, and the class presentation |

---

## 📄 License

Created for academic purposes as part of the Keiser University Python Programming course (Fall 2026).