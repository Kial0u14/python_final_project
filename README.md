# 🏠 Interactive Real Estate & Property Explorer

**Keiser University — Python Programming, Fall 2026 · Final Project**

**Authors:** Fernando Arguello · Diederick Gadea
**Instructor:** Miss Tania Castro
**Submission date:** `<Date>`


## 🧭 Overview

The **Interactive Real Estate & Property Explorer** is a desktop application that helps users browse, filter, and analyze property listings. It loads a master dataset of properties, lets the user search by price, city, and number of bedrooms, shows a photo of each selected property, and can produce inspection reports and search exports.

The project brings together four core areas of Python programming:

| Graphical User Interface | `customtkinter` | Input controls, results table, image pane, buttons, message boxes |
| Data Analysis | `pandas` | Loads `properties.csv`, filters on multiple conditions at once, computes statistics |
| Image Processing | `Pillow (PIL)` | Loads and resizes property photos without distortion, adds watermarks, saves edited images |
| File I/O & Persistence | `filedialog`, `csv`, `json` | Open/save dialogs, CSV/TXT report export, saved favorites and settings |

### Problem it solves
Looking through property listings in a plain spreadsheet is slow and hard to picture. This app puts searching, statistics, and photos in one window, so a buyer, agent, or inspector can narrow the options quickly and save what matters.

---

## ✨ Features

### 🔎 Search & Filtering
- **Max price** entry/slider
- **City / neighborhood** dropdown, filled in automatically from the dataset
- **Minimum bedrooms** selector
- All filters are applied **together** (multi-condition pandas query)
- Results appear in a sortable table/list view

### 📊 Analytics
For the current filtered results, the app shows:
- Total listings found
- Average price
- Average price per square foot
- Average price by city

### 🖼️ Photo Viewer & Editing
- Shows the photo for the selected listing automatically
- Resizes images to fit the pane **while keeping the aspect ratio**
- **Upload Photo**: choose any local `.jpg` / `.png` through a native file dialog
- **Watermark**: stamps text such as `INSPECTED` or `FOR SALE` onto the photo
- **Save** the edited image to disk

### 💾 Export & Persistence
- **Export to CSV**: save the current filtered results
- **Generate Report**: write a formatted `inspection_report.txt` with the selected listings and summary statistics
- **Favorites**: mark properties as favorites; they are saved to `favorites.txt` / `config.json` and loaded again the next time the app starts

### ⚠️ Error Handling
- Friendly message boxes for empty or invalid inputs (e.g., text typed in a price field)
- Clear handling of missing or corrupted CSV files
- Placeholder image when a property photo is missing
- Rejects unsupported image formats

---

## 🛠️ Tech Stack

- **Python** 3.10+
- **customtkinter**: modern-looking wrapper around Tkinter
- **pandas**: data loading, filtering, and aggregation
- **Pillow**: image loading, resizing, and drawing
- **Standard library**: `tkinter.filedialog`, `tkinter.messagebox`, `json`, `os` / `pathlib`

---

## 📁 Project Structure

> ✏️ *Update this tree so it matches your actual files.*

```
real-estate-explorer/
│
├── main.py                 # Entry point: launches the app
├── gui.py                  # GUI layout, widgets, and event handlers
├── data_manager.py         # pandas loading, filtering, and statistics
├── image_handler.py        # Pillow resizing, watermarking, saving
├── file_manager.py         # Export, reports, favorites/config persistence
│
├── data/
│   └── properties.csv      # Master dataset (15–20 mock listings)
│
├── images/                 # Property photos (.jpg / .png)
│   ├── house1.jpg          # Photo for the listing with ID 1
│   ├── house2.jpg
│   └── ...                 # house3.jpg, house4.jpg, ...
│
├── output/                 # Generated reports and edited images
│   ├── inspection_report.txt
│   └── search_results.csv
│
├── favorites.txt           # Saved favorite property IDs
├── config.json             # Saved user preferences
├── screenshots/            # Images used in this README
├── requirements.txt
└── README.md
```

---

## 🏗️ Software Architecture

The app is split into separate modules, each with one job. The GUI layer **never** handles data or images directly; it calls the matching manager module.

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
   │  (pandas)  │ │handler   │ │ (I/O, JSON,   │
   │            │ │ (Pillow) │ │  CSV, TXT)    │
   └─────┬──────┘ └────┬─────┘ └──────┬────────┘
         │             │              │
   properties.csv   images/     output/, favorites.txt, config.json
```

### Data Flow
1. **Startup:** `main.py` creates the window → `data_manager` loads `properties.csv` into a DataFrame → `file_manager` loads favorites/config.
2. **Search:** User sets filters → clicks **Search** → GUI checks the inputs → `data_manager.filter()` returns a filtered DataFrame → GUI fills the table and the stats labels.
3. **Select listing:** User clicks a row → GUI reads its `ImageFileName` → `image_handler` opens and resizes the photo → it appears in the image pane.
4. **Edit photo:** User clicks **Watermark** → `image_handler` draws the text → the user picks where to save it through `filedialog`.
5. **Export:** User clicks **Generate Report** / **Export CSV** → `file_manager` writes the file to the chosen location.
6. **Exit:** Favorites and preferences are saved for the next session.

### Pseudocode (Search)
```
ON search_button_click:
    max_price  ← read price input
    city       ← read city dropdown
    min_beds   ← read bedrooms input

    IF max_price is empty OR not a number:
        show error "Please enter a valid price"
        STOP

    results ← df WHERE Price <= max_price
                 AND (city == "All" OR City == city)
                 AND Bedrooms >= min_beds

    IF results is empty:
        show info "No properties match your criteria"
    ELSE:
        fill table with results
        update stats (count, avg price, avg $/sqft, avg by city)
```

### Lab Template Analysis
> ✏️ *Fill in using your Problem Analysis deliverable.*

| Element | Description |
|---|---|
| **Problem** | Users need a fast, visual way to search and compare property listings. |
| **Inputs** | `properties.csv`, user filters (max price, city, min bedrooms), image files, watermark text |
| **Known facts** | Every listing has an ID, Address, City, Price, Bedrooms, Bathrooms, SqFt, ImageFileName |
| **Outputs** | Filtered results table, summary statistics, displayed/edited photos, CSV export, `inspection_report.txt`, saved favorites |
| **Process** | Load → validate input → filter → aggregate → display → export/persist |

---

## ⚙️ Setup & Installation

### 1. Requirements
- Python **3.10 or newer** ([download](https://www.python.org/downloads/))

### 2. Get the project
```bash
git clone <your-repo-url>
cd real-estate-explorer
```
*(Or download and unzip the project folder.)*

### 3. (Optional) Create a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install pandas pillow customtkinter
```
or
```bash
pip install -r requirements.txt
```

### 5. Run the app
```bash
python main.py
```

---

## 📖 User Guide

> ✏️ *Replace each placeholder with a real screenshot from `screenshots/`.*

### Step 1: Launch the app
Run `python main.py`. The main window opens and the property dataset loads automatically.

![Main window](screenshots/01_main_window.png)

### Step 2: Search for properties
1. Enter a **maximum price**.
2. Choose a **city** from the dropdown (or "All").
3. Set the **minimum number of bedrooms**.
4. Click **Search**.

![Search results](screenshots/02_search.png)

### Step 3: Review the statistics
The summary panel updates with the number of listings, average price, average price per sq ft, and average price by city.

![Statistics](screenshots/03_stats.png)

### Step 4: View a property photo
Click any row in the results table. The property's photo appears in the image pane, scaled to fit.

![Photo viewer](screenshots/04_photo.png)

### Step 5: Upload or watermark a photo
- Click **Upload Photo** to choose a different image from your computer.
- Click **Watermark**, pick or type the text (e.g., `INSPECTED`), then save the edited image.

![Watermark](screenshots/05_watermark.png)

### Step 6: Save favorites
Select a property and click **Add to Favorites**. Favorites are still there the next time you open the app.

### Step 7: Export results
- **Export CSV** saves the current results table.
- **Generate Report** creates `inspection_report.txt` with the listing details and statistics.

![Report](screenshots/06_report.png)

---

## 🗂️ Dataset Format

`data/properties.csv` holds 15–20 mock listings with these columns:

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
- `pd.read_csv()` loads the dataset in a single call and handles type conversion.
- Boolean masks make multi-condition filtering short and easy to read.
- `groupby()` and `mean()` handle the statistics (such as average price by city) without hand-written loops.

### Image handling: Pillow
- `Image.thumbnail()` resizes while **keeping the aspect ratio**, so photos are never stretched.
- `ImageDraw` + `ImageFont` add the text watermark.
- `CTkImage` / `ImageTk` turn a PIL image into something the GUI can display.

### Error-handling strategy
- **Validate before processing:** inputs are checked before any pandas query runs.
- **`try` / `except`** around every file operation (`FileNotFoundError`, `pd.errors.EmptyDataError`, `PIL.UnidentifiedImageError`).
- **Fail gracefully:** errors show a message box instead of crashing; a missing photo shows a placeholder.

### Persistence: JSON + TXT
- `config.json` stores structured preferences (last city, theme, etc.) and is easy to read back.
- `favorites.txt` stores one property ID per line, which keeps it simple and readable by a person.

### Modular design
- Each module has one responsibility (GUI, data, images, files), so code is easier to test, debug, and divide between team members.

---

## ✅ Test & Verification Matrix

> ✏️ *Run each test yourself and fill in the **Observed Output** and **Result** columns honestly.*

| # | Test Case | Steps | Expected Output | Observed Output | Result |
|---|---|---|---|---|---|
| T1 | Load valid CSV | Start the app with a correct `properties.csv` | All listings load; city dropdown fills in | | ☐ Pass ☐ Fail |
| T2 | Missing CSV file | Rename/remove `properties.csv`, start the app | Error message box; app does not crash | | ☐ Pass ☐ Fail |
| T3 | Invalid / corrupted CSV | Use a CSV with missing columns or bad data | Error message explaining the problem | | ☐ Pass ☐ Fail |
| T4 | Valid multi-filter search | Max price 200000, City = Managua, Min beds 2 | Only matching rows shown; stats update | | ☐ Pass ☐ Fail |
| T5 | Search with empty fields | Leave price empty, click Search | Warning: "Please enter a valid price" | | ☐ Pass ☐ Fail |
| T6 | Non-numeric input | Type `abc` in price | Validation error message | | ☐ Pass ☐ Fail |
| T7 | Zero results | Max price = 1000 | Info message "No properties found"; table cleared | | ☐ Pass ☐ Fail |
| T8 | Statistics accuracy | Compare app stats with a manual calculation | Values match | | ☐ Pass ☐ Fail |
| T9 | Display photo | Select a listing | Correct photo shown, not distorted | | ☐ Pass ☐ Fail |
| T10 | Missing image file | Select a listing whose image is missing | Placeholder image / warning | | ☐ Pass ☐ Fail |
| T11 | Upload supported image | Upload a `.jpg` / `.png` | Image displayed and scaled | | ☐ Pass ☐ Fail |
| T12 | Upload unsupported format | Upload a `.txt` or `.pdf` | Error: unsupported format | | ☐ Pass ☐ Fail |
| T13 | Apply watermark & save | Watermark "INSPECTED", save | Saved file shows the watermark | | ☐ Pass ☐ Fail |
| T14 | Export CSV | Click Export CSV, choose a location | CSV contains the filtered rows | | ☐ Pass ☐ Fail |
| T15 | Generate report | Click Generate Report | `inspection_report.txt` created and formatted | | ☐ Pass ☐ Fail |
| T16 | Cancel file dialog | Open a save dialog and press Cancel | Nothing happens; no error | | ☐ Pass ☐ Fail |
| T17 | Favorites persistence | Add a favorite, close and reopen the app | Favorite is still listed | | ☐ Pass ☐ Fail |

---

## 🚧 Known Limitations & Future Work

- Dataset is mock data stored locally; there is no live listing API.
- Searching by address or keyword is not supported yet.
- **Possible improvements:**
  - Map view showing property locations
  - Price-distribution charts with `matplotlib`
  - Several photos per property (gallery)
  - Database storage (SQLite) instead of CSV

---

## 👥 Team & Contributions

| Member | Responsibilities |
|---|---|
| Fernando Arguello | `<e.g., pandas data layer, image processing, architecture>` |
| `<Partner Name>` | `<e.g., GUI layout, documentation, testing>` |

---

## 📄 License

Created for academic purposes as part of the Keiser University Python Programming course (Fall 2026).