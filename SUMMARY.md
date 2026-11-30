# 📋 Project Summary: Changes, Code Guide & Pending Work

**Project:** Interactive Real Estate & Property Explorer (Keiser University, Python Fall 2026, Final Project)
**Team:** Fernando Arguello · Diederick Gadea
**Covers:** all work since commit `e122eb8` ("Added README.md from claude"), up to the current working copy

> **Who this is for:** the team. It explains what changed, how the code works now, and what is still missing.
> Read sections 1–3 to get the big picture, use section 4 to study the code for the defense, and split up section 6 between you.

---

> 🆕 **Update 2026-11-29:** sections 1–5 describe the work up to the first version of this document (line counts and commit warnings are from then). Section 6 has the current status.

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
| `load_data(path)` | Reads the CSV inside `try/except`, turning every problem into `FileNotFoundError` / `ValueError`. | App startup, import |
| `clean_data(df)` / `check_rows()` | Checks: not empty, no extra values, required and unique columns, numeric values, price and size above zero, address and city present, unique IDs. Reports the bad row numbers. | `load_data()` |
| `import_csv(path)` | Only accepts `.csv`, then calls `load_data()`. | Import CSV button |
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
| Import | `on_import_csv_click`, `refresh_filter_options` | Replaces `self.df`, clears the image cache, refills the filters. On error keeps the old data. |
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
| Report: test matrix with observed outputs | ✅ filled in from automated runs (check by hand) | `README.md` |
| Setup instructions (`pip install pandas pillow customtkinter`) | ✅ (`requirements.txt` included) | `README.md` |

---

## 6. Pending work (to do before submitting)

**Submission date: November 30, 2026.**

### ✅ Done since the first version of this document
- `.gitignore` added and `__pycache__` removed from the repository.
- CSV "extra values" crash fixed: `load_data()` now uses `try/except` and `clean_data()` validates the file.
- **Import CSV** button: `dm.import_csv()` + `gui.on_import_csv_click()` replace the loaded data.
- `requirements.txt` created.
- Test matrix T1–T18 filled in from automated runs; repository URL and date added to the README.

### 🔴 Must do
| # | Task | Details |
|---|---|---|
| 1 | **Commit and push** the latest changes | Then the partner runs `git pull`. |
| 2 | **Screenshots** | Create `screenshots/` with `01_main_window.png` … `06_report.png` (names used in the README). |
| 3 | **Check the test matrix by hand** | The results come from a script with simulated dialogs; try the steps yourselves before the defense. |
| 4 | **Finish the README** | Team & Contributions table, Lab Template Analysis, remove the ✏️ notes. |

### 🟡 Should check
- Ask the instructor whether **cards** count as the "table or list view".
- Run the app on the partner's computer (`pip install -r requirements.txt`, `python main.py`).
- At the minimum window size (950 × 600) **Generate Report** and **Export CSV** are cut off. Present with the window maximized, or raise `minsize` in `gui.py`.

### 🟢 Optional
- Sorting buttons (`dm.sort_properties()` already exists).
- Make the "Max price" label update when the slider is moved from code.
- Cards adapt the number of columns to the window width.

---

## 7. How the work was tested

Latest run (2026-11-29): **52 of 52 checks passed**, covering README tests T1–T18 against the real app, with file dialogs and message boxes simulated. T5 and T6 only apply to `parse_search_inputs()` because the app uses a slider. See the README's Test & Verification Matrix for the observed outputs.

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
