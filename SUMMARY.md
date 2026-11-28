# 📋 Project Summary: Changes, Code Guide & Pending Work

**Project:** Interactive Real Estate & Property Explorer (Keiser University, Python Fall 2026, Final Project)
**Team:** Fernando Arguello · Diederick Gadea
**Covers:** all work since commit `e122eb8` ("Added README.md from claude"), up to the current working copy

> **Who this is for:** the team. It explains what changed, how the code works now, and what is still missing.
> Read sections 1–3 to get the big picture, use section 4 to study the code for the defense, and split up section 6 between you.

---

## Contents

1. [Where the project started](#1-where-the-project-started)
2. [Where the project is now](#2-where-the-project-is-now)
3. [Timeline of changes](#3-timeline-of-changes)
4. [Code guide, module by module](#4-code-guide-module-by-module)
5. [PDF requirements: what is covered](#5-pdf-requirements-what-is-covered)
6. [Pending work (to do before submitting)](#6-pending-work-to-do-before-submitting)
7. [How the work was tested](#7-how-the-work-was-tested)
8. [Concepts to be ready to explain in the defense](#8-concepts-to-be-ready-to-explain-in-the-defense)

---

## 1. Where the project started

At commit `e122eb8` the project had:

| File | Lines | State |
|---|---|---|
| `main.py` | 5 | Only read `properties.csv` with pandas and printed it. It did **not** start the app. |
| `gui.py` | 68 | A window with the sidebar (City, Max price slider, Min bedrooms, Min bathrooms, Search). The **Search** button only `print()`ed the filter values. The city list was hard-coded. The results area only said "Results will appear here". |
| `data_manager.py` | 81 | `load_data()` crashed when the file was missing: it printed a message and then returned a variable that did not exist. `validate_columns()` existed but was never called. `filter_properties()` worked. `compute_stats()` returned `[]` whenever there were results (unfinished). |
| `README.md` | — | Generic template: described files that did not exist (`image_handler.py`, `file_manager.py`, `data/properties.csv`) and features that were not built. |
| `images/` | — | Files named `House1.jpeg` … `House19.jpeg`, but the CSV expects `house1.jpg` … `house20.jpg`, so **no photo would ever load**. |

**None** of the image, export, or favorites requirements were built yet.

---

## 2. Where the project is now

### Files

```
python_final_project/
├── main.py            9 lines    Starts the app (creates gui.App and runs it)
├── gui.py           710 lines    Window, sidebar, cards, popups, photo panel (CustomTkinter)
├── data_manager.py  269 lines    pandas: load, validate, filter, statistics
├── image_handler.py 182 lines    Pillow: load, resize, placeholder, watermark, save   (NEW)
├── file_manager.py  192 lines    CSV export, inspection report, favorites             (NEW)
├── properties.csv                20 listings (Miami, Orlando, Tampa, Jacksonville, Fort Lauderdale)
├── images/                       house1.jpg … house20.jpg (renamed to match the CSV)
├── output/                       Suggested folder for exports and edited photos
├── favorites.txt                 Created on the first ★ click (one ID per line)
├── README.md                     Project report (updated to match the real code)
└── SUMMARY.md                    This document
```

### Architecture (the rule we follow)

`gui.py` **never** does pandas, Pillow, or file writing itself. It reads the widgets, calls a manager module, and shows the result or the error.

```
                 main.py
                    │ creates
                 gui.py  (App + PhotoPanel)
        ┌───────────┼──────────────┐
  data_manager  image_handler  file_manager
   (pandas)       (Pillow)     (CSV / TXT files)
        │           │              │
 properties.csv   images/    output/, favorites.txt
```

**Error pattern used everywhere:** the manager modules `raise ValueError` / `FileNotFoundError` with a readable message → `gui.py` catches it → shows a `messagebox`. The app never crashes on bad input or bad files.

### What the user can do now

1. Open the app (maximized window) and see all 20 listings as **cards** with photos.
2. Filter by city, max price, min bedrooms, min bathrooms, and **Favorites only**, then **Search**; **Reset filters** to go back.
3. See a summary line (count, average price, average $/sq ft) that updates on every search.
4. **View statistics**: popup with the full summary and the **average price by city** table.
5. **View details** on a card: popup with the photo and that property's statistics compared with its city.
6. In that popup: **Upload Photo**, **Watermark** (preset or custom text), **Save image**, **Reset**.
7. **Export CSV** and **Generate Report** (`inspection_report.txt`) for the listings currently shown.
8. Star ☆ properties as **favorites**; they are saved to `favorites.txt` and still there after reopening the app.

---

## 3. Timeline of changes

Steps in the order they were done. Each step was tested before moving on (see section 7).

| # | Step | What changed | Why |
|---|---|---|---|
| 1 | **Rewrote `data_manager.py`** to match the README | `load_data()` now validates (missing file, empty file, corrupted file, missing columns, non-numeric values) and raises clear errors. Added `parse_search_inputs()`, `sort_properties()`, and finished `compute_stats()`. `get_cities()` uses `unique()`. Added `DEFAULT_CSV_PATH`, so the CSV is found wherever the app is started from. | `load_data()` crashed; stats were unfinished; README requires validation and error messages. |
| 2 | **Renamed the images** `HouseN.jpeg` → `houseN.jpg` and documented the naming rule in the README | Photos now match `ImageFileName` in the CSV. | Without this, no photo could load (and macOS/Linux are case-sensitive). |
| 3 | **Property cards in `gui.py`** | Search now really filters (via `data_manager`) and shows one card per house (photo, price, address, city, bd/ba/sq ft) in a scrollable 3-column grid. City list and price-slider range come from the CSV. Added **Reset filters**, the summary line, a "no results" message, a placeholder for missing photos, and style constants (colors and fonts in one place). | PDF: results list view + dynamic filtering + user feedback. |
| 4 | **`main.py` starts the app** | `main()` creates `App()` and calls `mainloop()`. | README says `python main.py` runs the app. |
| 5 | **Maximized window** + README brought up to date + first full test pass | Window opens maximized but keeps its title bar. README got the ✅/🚧 status legend and the real file tree. | Your request; README must match the code. |
| 6 | **Statistics popups** | Each card got a **View details** button and the sidebar got **View statistics**. New `compute_city_stats()` and `compute_property_stats()` in `data_manager`. Popups size themselves to their content and are centered. | PDF: "average price by city" was computed but never displayed. |
| 7 | **Photos: new `image_handler.py`** + `PhotoPanel` | Image pane in the details popup with **Upload Photo** (native dialog, rejects unsupported/damaged files), **Watermark** (semi-transparent banner, text auto-sized), **Save image** (native dialog, JPG/PNG, full resolution), and **Reset**. Card images now go through `image_handler` too. | PDF section 3 (Image Handling, 20 pts) and file dialogs. |
| 8 | **Exports: new `file_manager.py`** | **Export CSV** (same columns as `properties.csv`) and **Generate Report** (`inspection_report.txt` with date, filters used, statistics, city table, every listing). Both suggest the `output/` folder. Clear errors if the file is open in Excel. | PDF section 4: Data Export. |
| 9 | **Favorites** | ☆/★ on each card and in the details popup, saved to `favorites.txt` on every click; **Favorites only** switch; favorites marked in the report. | PDF section 4: Settings/Favorites persistence. |
| 10 | **README** updated after every step | Features, file tree, data flow, pseudocode, user guide, design decisions, and test steps all describe the real app. | Documentation is 15 pts. |

### Size of the change

Compared with `e122eb8`: `gui.py` grew from 68 to 710 lines, `data_manager.py` from 81 to 269, `main.py` was rewritten, and two new modules were added (`image_handler.py`, `file_manager.py`).

> ⚠️ **Most of this work is not committed yet.** Only step 1 (in commit `7ff85fd`) is in git. `gui.py`, `main.py`, `image_handler.py`, `file_manager.py`, the README updates, and `images/house20.jpg` are only on Fernando's computer. **Commit and push before your partner starts.** See section 6.

---

## 4. Code guide, module by module

Study the files in this order: `data_manager` → `image_handler` → `file_manager` → `gui` → `main`. The first three do not depend on the GUI, so they are easier to read and test on their own.

### 4.1 `data_manager.py` (pandas)

| Function | What it does | Where it is used |
|---|---|---|
| `validate_columns(df)` | Raises `ValueError` listing any missing required columns. | `load_data()` |
| `load_data(path)` | Reads the CSV, then checks: file exists, not empty, readable, required columns present, numeric columns really numeric (reports the bad row numbers). Cleans text and sets int types. | App startup |
| `get_cities(df)` | `["All"]` + sorted unique cities, for the dropdown. | Sidebar |
| `parse_search_inputs(price, beds)` | Converts typed text to numbers ("Please enter a valid price."). **Not used yet**: the GUI uses a slider. Ready if a text entry is added. | — |
| `filter_properties(df, max_price, city, min_beds, min_bath, min_sqft)` | **Multi-condition filter** with a boolean mask: starts with all `True` and applies `mask &= condition` for every filter that is set. | Search |
| `filter_favorites(df, ids)` | Keeps only listings whose ID is in the favorites set (`isin`). | Favorites only |
| `sort_properties(df, column, ascending)` | Sorts by a column. **Not used yet** (optional sorting feature). | — |
| `compute_stats(df)` | count, avg price, avg $/sq ft, min/max price, avg beds/baths, avg price by city (`groupby`). Returns zeros for an empty DataFrame. | Summary line, statistics popup, report |
| `compute_city_stats(df)` | One row per city: Listings, AvgPrice, AvgPriceSqFt (`groupby().agg()`). | Statistics popup, report |
| `compute_property_stats(df, id)` | One listing vs. its city and the whole dataset: $/sq ft, city averages, % above/below city average, price rank. | Details popup |
| `get_by_id(df, id)` | Returns one listing or raises `ValueError`. | `compute_property_stats()` |

**Average price per sq ft** is the average of each house's `Price / SqFt`, not total price ÷ total sq ft. Be ready to explain this choice.

### 4.2 `image_handler.py` (Pillow)

| Function | What it does |
|---|---|
| `is_supported(path)` / `load_image(path)` | Only `.jpg/.jpeg/.png`. Opens the file, fixes phone-photo rotation (`exif_transpose`), converts to RGB. Damaged or fake images raise `ValueError`. |
| `load_property_image(filename)` | Loads a listing's photo from `images/`; returns `(image, found)`, using a placeholder if the file is missing. |
| `crop_to_fill(img, size)` | `ImageOps.fit`: fills the size exactly by cropping the edges. Used for cards so all cards are the same size. **No stretching.** |
| `fit_within(img, max_size)` | `thumbnail()` on a copy: shrinks the **whole** photo to fit, keeping the aspect ratio. Used in the image pane. |
| `make_placeholder(size)` | Grey "No photo available" image. |
| `get_font(size)` | Bold system font (Arial Bold, Segoe UI Bold…) or Pillow's default font. |
| `add_watermark(img, text)` | Draws a semi-transparent black banner + white text on a **transparent layer**, then merges it with `Image.alpha_composite`. Font size is based on the photo width and shrinks until the text fits. Returns a **new** image (the original is untouched). |
| `save_image(img, path)` | Saves JPG (quality 92) or PNG; creates the folder; errors become `ValueError`. |
| `suggested_filename(name, text)` | `house2.jpg` + `FOR SALE` → `house2_for_sale.jpg`. |

### 4.3 `file_manager.py` (files)

| Function | What it does |
|---|---|
| `ensure_output_dir()` | Creates `output/` if needed. |
| `check_extension(path, ext)` | Rejects the wrong extension. |
| `write_text_file(path, text, encoding)` | Shared writer: turns "file is open in Excel" (`PermissionError`) and other OS errors into a readable `ValueError`. |
| `export_results_csv(df, path)` | Writes the current results with the same 8 columns as `properties.csv` (UTF-8 with BOM so Excel shows accents). The file can be loaded back by the app. |
| `describe_filters(filters)` | Turns the last search's filters into readable lines for the report. |
| `build_report_text(df, filters, favorites=…)` | Builds the full report: header and date, filters used, summary statistics, average price by city, one block per listing (favorites marked ★). 78 characters per line. |
| `write_report(df, path, filters, favorites)` | Builds and saves the `.txt`. |
| `load_favorites()` / `save_favorites(ids)` | `favorites.txt`, one ID per line. A missing file means no favorites; damaged lines are skipped. |

### 4.4 `gui.py` (CustomTkinter)

**Constants at the top:** fonts, colors, card/popup image sizes, number of card columns. Change the look here.

**`class App(ctk.CTk)`**: the main window.

| Group | Methods | Notes |
|---|---|---|
| Startup | `__init__`, `maximize_window`, `load_properties` | Loads data and favorites, builds the layout, shows all cards. `after(0, maximize_window)` because CustomTkinter resets the window size right after creating it. |
| Layout | `build_sidebar`, `build_main_area` | Sidebar = filters + **Analytics & Export** buttons. Main area = title, summary line, scrollable card grid. |
| Search | `on_search_click`, `on_reset_click`, `menu_to_number`, `update_price_label` | `menu_to_number`: "Any" → `None`, "5+" → 5. Saves `self.current_filters` for the report. |
| Cards | `display_properties`, `clear_results`, `create_property_card`, `update_stats`, `get_card_image` | `self.current_results` = what is on screen (used by statistics and exports). Card images are cached in `self.image_cache`. |
| Favorites | `toggle_favorite`, `create_favorite_button`, `style_favorite_button`, `update_favorites_switch_label` | `self.favorite_buttons` maps ID → star buttons, so the card and popup stars stay in sync. |
| Popups | `create_popup`, `show_popup`, `add_stat_row`, `show_property_popup`, `show_overall_stats_popup` | Popups are built hidden, sized to their content, centered, then shown. `grab_set()` makes them modal; `Esc` closes them. |
| Export | `has_results_to_export`, `on_export_csv_click`, `on_generate_report_click`, `open_file` | Opens the save dialog → calls `file_manager` → shows the result. Cancel = do nothing. |

**`class PhotoPanel(ctk.CTkFrame)`**: the image pane inside the details popup.
- `original_image` = the listing's photo, `base_image` = the photo without watermark (original or uploaded), `current_image` = what is shown and saved.
- `on_upload_click`, `on_watermark_click`, `on_save_click`, `on_reset_click`, `refresh_photo`.
- The watermark is always applied to `base_image`, so a second watermark **replaces** the first instead of stacking.

### 4.5 `main.py`

`main()` → `App()` → `app.mainloop()`. Run with `py main.py` (or `python main.py` inside `.venv`).

---

## 5. PDF requirements: what is covered

| PDF requirement | Status | Where |
|---|---|---|
| GUI inputs: max price, city dropdown, min bedrooms | ✅ (+ min bathrooms, favorites only) | `gui.build_sidebar` |
| Table/list view of results | ✅ as scrollable **cards**. Ask the instructor whether cards count as a list view. | `gui.display_properties` |
| Dedicated image display pane | ✅ in the **View details** popup | `gui.PhotoPanel` |
| Buttons "Search", "Upload Photo", "Generate Report" | ✅ | sidebar + popup |
| User feedback for invalid input / missing files | ✅ message boxes + "no results" message | everywhere |
| Load `properties.csv` into a DataFrame on startup | ✅ | `dm.load_data` |
| Dynamic multi-condition filtering | ✅ | `dm.filter_properties` |
| Statistics: avg $/sq ft, total listings, avg price by city | ✅ | `dm.compute_stats`, `dm.compute_city_stats` |
| Display photo of selected listing | ✅ | cards + details popup |
| Resize/crop without distortion | ✅ `ImageOps.fit` (cards) and `thumbnail` (pane) | `image_handler` |
| Watermark/banner + save to disk | ✅ | `ih.add_watermark`, `ih.save_image` |
| Native `filedialog` open/save | ✅ upload, save image, export CSV, report | `gui` |
| Export CSV or `inspection_report.txt` | ✅ both | `file_manager` |
| Favorites/settings persist between runs | ✅ `favorites.txt` | `fm.load_favorites` / `save_favorites` |
| `properties.csv` with 15–20 listings and the 8 columns | ✅ 20 listings | `properties.csv` |
| `images/` folder with matching photos | ✅ 20/20 photos found | `images/` |
| Report: architecture, setup, design choices, test matrix | ✅ written in `README.md` | `README.md` |
| Report: **user guide with screenshots** | ❌ **screenshots missing** | see section 6 |
| Report: **test matrix with observed outputs** | ❌ **columns empty** | see section 6 |
| Setup instructions (`pip install pandas pillow customtkinter`) | ✅ (`requirements.txt` missing) | `README.md` |

---

## 6. Pending work (to do before submitting)

### 🔴 Must do

| # | Task | Details | Suggested owner |
|---|---|---|---|
| 1 | **Commit and push the current work** | Most of the work is uncommitted (see the warning in section 3). Also add a `.gitignore` with `__pycache__/`, `.venv/`, `output/`, and `favorites.txt`, so personal and generated files are not committed. | Fernando (now) |
| 2 | **Take the user-guide screenshots** | Create `screenshots/` and save `01_main_window.png`, `02_search.png`, `03_stats.png`, `04_photo.png`, `05_watermark.png`, `06_report.png` (names already used in the README). Then delete the ✏️ note in the User Guide. | Partner |
| 3 | **Fill in the Test & Verification Matrix** (README, T1–T17) | Run each test by hand and write the **Observed Output** and **Pass/Fail**. Section 7 shows what we already saw so you know what to expect. | Partner |
| 4 | **Fix the CSV "extra values" bug** | A CSV row with more values than the header (e.g. `1,a,Miami,1,3,2,1000,h.jpg,EXTRA`) crashes `load_data()` with a `TypeError`. pandas treats the extra values as row labels, so `i + 2` in the bad-row message fails. Fix: read with `index_col=False` or check `len(df.columns)`, and turn it into a `ValueError`. Re-test T3. | Fernando (refactor) |
| 5 | **Create `requirements.txt`** | `pandas`, `pillow`, `customtkinter` (versions in use: pandas 3.1.1, Pillow 13.0.0, customtkinter 6.0.0). Then remove the "planned" note in README Setup. | Either |
| 6 | **Finish the README placeholders** | `Submission date: <Date>`, `git clone <your-repo-url>`, the **Team & Contributions** table (real responsibilities), the Lab Template Analysis (fill from your Problem Analysis deliverable), and remove the remaining ✏️ notes (lines with "✏️"). | Both |

### 🟡 Should check

| # | Task | Details |
|---|---|---|
| 7 | Ask the instructor whether **cards** count as the "table or list view". | If not, add a simple table (e.g. `ttk.Treeview`) as a second view. |
| 8 | Test on the **partner's computer**. | Different screen size, scaling, and Python install. Confirm `py main.py` works after `pip install pandas pillow customtkinter`. |
| 9 | Decide the README name for the "average price per sq ft" method. | Average of each house's `Price / SqFt` (what we do) vs. total price ÷ total sq ft. Know which one and why. |
| 10 | Clean up the README's "Known Limitations" before submitting. | It should only list real limitations. |

### 🟢 Optional improvements (only if there is time)

- **Sorting** buttons (price / sq ft) using the existing `dm.sort_properties()`.
- **Minor:** the "Max price" label does not update when the slider is moved **from code** (dragging works).
- Save preferences (last filters, theme) to `config.json`.
- Let an uploaded photo replace the listing's photo on its card.
- Cards adapt the number of columns to the window width (currently fixed at 3).

---

## 7. How the work was tested

Every step was tested with scripts that drive the real app and with screenshots. Results from the latest runs:

| Area | What was checked | Result |
|---|---|---|
| Data loading | Valid CSV (20 rows, 8 columns); missing file; empty file; missing columns; non-numeric price; header only | ✅ all show a clear error, no crash |
| Data loading | Row with extra values | ❌ crash (pending task #4) |
| Filtering | 720 filter combinations compared against a manual calculation | ✅ 0 mismatches |
| Statistics | count, avg price, avg $/sq ft, avg by city, per-property comparison vs. manual calculation | ✅ match |
| Cards | All 20 shown at startup; search shows exactly the matching cards; zero results message; missing photo → placeholder | ✅ |
| Popups | Details and statistics open, fit the screen, close with Close/Esc; zero results → info message | ✅ |
| Photos | Upload jpg/png (incl. transparent PNG); reject `.txt` and fake `.png`; watermark (and replace); long text fits; save JPG/PNG at full size; cancel dialogs; reset | ✅ |
| Export | CSV has exactly the filtered rows and loads back; report contains filters, stats, city table, all listings, fits 78 chars; cancel; zero results; file locked by another program → error message | ✅ |
| Favorites | Toggle saves immediately; card and popup stay in sync; favorites only (+ other filters); damaged `favorites.txt` handled; **close and reopen keeps favorites** (T17) | ✅ |
| Window | Opens maximized; `main.py` works from any folder | ✅ |

**To re-test by hand:** follow the steps in the README's Test & Verification Matrix (T1–T17).

---

## 8. Concepts to be ready to explain in the defense

1. **Why separate modules?** One job per module; the GUI only handles widgets and calls the managers. Easier to test, debug, and split between team members.
2. **Boolean mask filtering:** `mask = pd.Series(True, ...)` then `mask &= df["Price"] <= max_price`, etc. All conditions are applied together.
3. **`groupby`:** `df.groupby("City")["Price"].mean()` gives the average price by city without loops.
4. **Raise in the module, show in the GUI:** why `data_manager` raises `ValueError` instead of printing or showing a message box itself.
5. **`ImageOps.fit` vs `thumbnail`:** fit crops to fill an exact size (cards), thumbnail shrinks the whole photo (image pane). Neither stretches the image.
6. **Watermark:** drawn on a transparent RGBA layer, merged with `alpha_composite`; applied to the un-watermarked photo so it can be replaced.
7. **`lambda pid=row["ID"]: ...`:** the default argument saves each card's own ID; without it every button would open the last property.
8. **Keeping a reference to `CTkImage`** (`self.preview_image`): otherwise Python deletes the image and the label goes blank.
9. **Why favorites are saved on every click**, not only on exit (no data lost if the app closes unexpectedly).
10. **File dialogs:** `askopenfilename` / `asksaveasfilename` return `""` on Cancel, so the code checks `if not path: return`.
11. **Error handling for files:** `FileNotFoundError`, `pd.errors.EmptyDataError`, `pd.errors.ParserError`, `PIL.UnidentifiedImageError`, `PermissionError` (file open in Excel).
12. **Why the window uses `after(0, ...)` to maximize** and popups use `grab_set()` (modal) and are sized after their content is built.
