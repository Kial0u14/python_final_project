# Interactive Real Estate & Property Explorer

Keiser University, Python Programming (Fall 2026), Final Project

- Authors: Fernando Arguello and Diedericks Gadea
- Instructor: Miss Tania Castro
- Submission date: December 2, 2026

---

## 1. What the project is

This is a desktop application, written in Python, for browsing a small list of houses for sale. When it opens, it reads a file with 20 property listings and shows each one as a card with its photo, price, address and size. From there the user can narrow the list down with a few filters, look at the numbers behind the results (averages, price per square foot, prices by city), open a property to see how it compares with the rest of its city, mark photos with a watermark such as "INSPECTED" or "SOLD", keep a list of favorites, and save the results as a CSV file or a text report.

The assignment asked us to combine four parts of Python in one program, and each one has its own file in the project:

| Part | Library we used | File |
|---|---|---|
| Graphical interface | customtkinter (built on tkinter) | `gui.py` |
| Data analysis | pandas | `data_manager.py` |
| Image processing | Pillow | `image_handler.py` |
| Files and saving data | tkinter's file dialogs, `os`, `json` | `file_manager.py` |

---

## 2. Problem analysis

### The problem

Someone looking for a house (or an agent or inspector working with listings) usually gets them as a spreadsheet: one row per house, a lot of numbers and no pictures. With that, simple questions take a lot of manual work. Which houses in Miami are under $650,000 and have at least three bedrooms? Is this house expensive for its city? What is the average price per square foot of what I am looking at? On top of that, there is no easy way to keep track of the houses you liked or to share a summary with someone else.

Our goal was a program that answers those questions in a few clicks and shows the photos next to the data.

### Inputs

What the program receives, from files and from the user:

| Input | Where it comes from | Format |
|---|---|---|
| Property listings | `properties.csv`, read when the app starts (or another CSV through Import CSV) | 8 columns: ID, Address, City, Price, Bedrooms, Bathrooms, SqFt, ImageFileName |
| Property photos | The `images/` folder | `.jpg` files named after the listing (`house1.jpg` for ID 1) |
| Search filters | The sidebar | City (dropdown), maximum price (slider), minimum bedrooms and bathrooms (dropdowns), "Favorites only" switch |
| Watermark text | The details window | One of the presets (INSPECTED, FOR SALE, SOLD, UNDER CONTRACT) or any typed text |
| Uploaded photo | A file chosen with the open dialog | `.jpg`, `.jpeg` or `.png` |
| Where to save | The save dialogs | Any folder (the `output/` folder is suggested) |
| Favorites | Clicking the star on a card | Saved by property ID |

### Outputs

What the program gives back:

| Output | Description |
|---|---|
| Property cards | One card per house that matches the filters, with photo, price, address, city, bedrooms, bathrooms and square feet |
| Summary line | Number of listings found, average price and average price per square foot, updated after every search |
| Statistics window | Total listings, average price, average price per sq ft, lowest and highest price, average bedrooms and bathrooms, and a table with the average price by city |
| Property details window | The photo, price per sq ft, the averages of its city, how far above or below the city average it is, and its price rank (1 = cheapest) |
| Edited photo | The photo with a watermark, saved as a new `.jpg` or `.png` file |
| `search_results.csv` | The listings on screen, with the same columns as the original file |
| `inspection_report.txt` | A text report with the date, the filters used, the statistics, the city table and every listing |
| `favorites.txt` and `watermarks.json` | Small files that keep the favorites and the watermarks after the app is closed |
| Error messages | A message box explaining what went wrong (bad file, unsupported image, nothing to export, etc.) |

### Known facts and assumptions

These are the things we know about the data, or decided to take as true, before writing any code:

- Every listing has the same 8 columns, and the ID is unique. Price, Bedrooms, Bathrooms and SqFt are numbers.
- Prices and sizes are always greater than zero. IDs, bedrooms and bathrooms cannot be negative. Bedrooms are whole numbers, but bathrooms can be halves (2.5 means two full baths and a half bath).
- The dataset has 20 listings, 4 in each of 5 Florida cities: Miami, Orlando, Tampa, Jacksonville and Fort Lauderdale. Prices go from $179,000 to $890,000.
- Each photo is in the `images/` folder and is named `house` + the ID + `.jpg`. The name has to match the `ImageFileName` column exactly.
- Price per square foot = Price / SqFt. The averages are simple means of the listings on screen. For the average price per sq ft we first calculate it for each house and then take the average.
- A file can be missing or broken, so the program cannot assume the CSV or a photo is always correct.
- The original photos should never be changed; edits are saved as new files.

### How we solve it

The general idea is: load the data once, check it, and from then on every click filters or summarizes that same table.

1. **Load and check the data.** When the app starts, `data_manager.load_data()` reads the CSV with pandas and `clean_data()` checks it: the columns exist, the numbers are numbers, there are no negative or zero values where they make no sense, no repeated IDs. If something is wrong, the user sees a message with the row number and the program keeps running.
2. **Show everything.** Every listing becomes a card. The city list and the range of the price slider come from the data itself, so they also work with a different file.
3. **Filter.** When the user clicks Search, we combine all the filters in one pandas condition (a "mask"): price at most X, and city equal to Y, and at least N bedrooms, and so on. Only the rows that meet all of them stay.
4. **Summarize.** pandas calculates the totals and averages of what is left, and `groupby` gives the averages by city.
5. **Work with photos.** Pillow opens each photo and resizes it without stretching it. The watermark is drawn on a transparent layer and then merged with the photo.
6. **Save.** The results can be written to a CSV or a text report, and the favorites and watermarks are saved in small files so they are still there next time.

The search, written as pseudocode:

```
when the user clicks Search:
    if no data was loaded:
        show an error and stop

    read the city, the maximum price, the minimum bedrooms and bathrooms
    ("Any" means that filter is not used, "5+" means 5 or more)

    results = listings where Price <= maximum price
                       and (city is "All" or City = city)
                       and Bedrooms >= minimum bedrooms
                       and Bathrooms >= minimum bathrooms
    if "Favorites only" is on:
        keep only the favorites

    remember the filters (they go in the report)
    update the summary line
    if results is empty:
        show "No properties match your criteria"
    else:
        draw one card per listing, 3 per row
```

---

## 3. How the program is organized

Each file has one job. The interface (`gui.py`) never reads files, calculates statistics or edits images by itself: it asks the module in charge and shows the result. When one of those modules finds a problem it raises an error with a clear message, and the interface shows it in a message box instead of crashing.

```
                  main.py
               (starts the app)
                     |
                   gui.py
        (window, buttons, cards, popups)
          /          |            \
 data_manager   image_handler   file_manager
   (pandas)       (Pillow)      (CSV, TXT, JSON)
      |              |               |
properties.csv    images/      output/, favorites.txt,
                                watermarks.json
```

Project files:

```
python_final_project/
    main.py              starts the app
    gui.py               the window and everything the user clicks
    data_manager.py      loading, checking, filtering and statistics
    image_handler.py     opening, resizing, watermarking and saving photos
    file_manager.py      CSV export, the report, favorites and watermarks
    properties.csv       the 20 listings
    images/              house1.jpg ... house20.jpg
    screenshots/         the pictures used in this README
    requirements.txt     libraries to install
    SUMMARY.md           our notes to study the code and prepare the presentation
    README.md            this file
```

`output/`, `favorites.txt` and `watermarks.json` are created by the app on each computer, so they are not in the repository.

---

## 4. Setup

You need Python 3.10 or newer.

```bash
git clone https://github.com/Kial0u14/python_final_project.git
cd python_final_project
pip install -r requirements.txt
python main.py
```

`requirements.txt` installs pandas, Pillow and customtkinter. A virtual environment is optional (`python -m venv .venv`, then `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on macOS and Linux).

The window opens maximized. It can be made smaller down to 950 x 600, but below that some sidebar buttons are cut off.

If Windows says `No module named 'pandas'`, the libraries were installed for a different Python. Activate the virtual environment first, or use `py main.py`.

---

## 5. User guide

### Opening the app

Run `python main.py`. The listings load by themselves and every house appears as a card.

![Main window](screenshots/01_main_window.png)

### Searching

Choose a city (or leave "All"), move the price slider, and pick the minimum bedrooms and bathrooms. Then click Search. To see everything again, click Reset filters.

![Search results](screenshots/02_search.png)

### Statistics

The line under the title always shows how many houses are on screen, their average price and their average price per square foot. View statistics, in the sidebar, opens a window with more numbers and the average price by city. It closes with Close or the Esc key.

![Statistics](screenshots/03_stats.png)

### Details of a property

View details on a card opens a window with the photo and the numbers of that house compared with its city.

![Property details](screenshots/04_photo.png)

### Watermarks and photos

In the details window, pick a watermark from the list (or type your own) and click Watermark. The watermark stays on that property, on its card and in its details, even after closing the app. Reset removes it. Save image saves a copy of the photo with the watermark. Upload Photo lets you try a photo from your computer; that one is only temporary, and files that are not `.jpg`, `.jpeg` or `.png` are rejected.

![Watermark](screenshots/05_watermark.png)

### Favorites

The star button next to View details marks a house as a favorite (it turns gold). Clicking it again removes it. With the Favorites only switch on, Search shows only your favorites. They are saved right away, so they are still there the next time you open the app.

### Importing another file

Import CSV, at the top right, loads a different file with the same columns. If the file has a problem, a message says what is wrong and the current listings stay on screen. To go back to the original data, import `properties.csv` again or restart the app.

### Exporting

Export CSV and Generate Report, in the sidebar, save the houses that are on screen. The save window suggests the `output/` folder. After saving the report, the app asks if you want to open it. Cancel in any save window simply does nothing.

![Inspection report](screenshots/06_report.png)

---

## 6. Dataset format

| Column | Type | Example |
|---|---|---|
| ID | whole number | 1 |
| Address | text | 120 Palm Grove Ave |
| City | text | Miami |
| Price | number | 425000 |
| Bedrooms | whole number | 3 |
| Bathrooms | number | 2 |
| SqFt | whole number | 1650 |
| ImageFileName | text | house1.jpg |

First rows of `properties.csv`:

```csv
ID,Address,City,Price,Bedrooms,Bathrooms,SqFt,ImageFileName
1,120 Palm Grove Ave,Miami,425000,3,2,1650,house1.jpg
2,48 Coral Way,Miami,610000,4,3,2300,house2.jpg
3,905 Bayshore Dr,Miami,289000,2,2,1100,house3.jpg
```

To add a house, add a row with the next ID (for example 21) and save its photo in `images/` as `house21.jpg`. Use lowercase and no leading zeros. Windows does not care about upper or lower case in file names, but macOS and Linux do. If a photo is missing, the app shows a grey "No photo available" image instead.

---

## 7. Design decisions

**CustomTkinter for the interface.** It is tkinter with a more modern look (dark mode, rounded buttons), so it was easy to learn and needed no extra setup. It also works with tkinter's standard open/save dialogs and message boxes, which the project requires. PyQt was an option, but it is much bigger than what we needed.

**pandas for the data.** It reads the CSV in one line, it lets us combine all the filters in a single condition, and `groupby` calculates the averages by city without writing loops.

**Checking the CSV before using it.** Since the user can import any file, a bad value could break the calculations (a size of 0 would mean dividing by zero). So everything is checked once, when the file is loaded, and the error message says which row has the problem.

**Two ways of resizing photos.** The source photos have different shapes. On the cards we crop them to the same size (260 x 160) so the grid looks even. In the details window we shrink the whole photo to fit (420 x 300) so nothing is cut. Neither one stretches the image.

**Watermarks.** The text is drawn on a transparent layer with a dark half-transparent banner behind it, and the font gets smaller until the text fits, so short and long texts both look right. We only save the text of the watermark (in `watermarks.json`) and draw it again each time, so the original photos are never modified.

**Errors.** The data, image and file modules raise an error with a readable message; the interface catches it and shows it. The user never sees a crash, and choices like the price slider and the dropdowns mean the filters can never receive invalid values.

**Saving files.** The CSV export uses the same columns as the original, so it opens in Excel and can be imported back into the app. The report is plain text with fixed-width columns so it can be read anywhere. Favorites are a plain list of IDs (`favorites.txt`) and are saved on every click, so nothing is lost if the app closes unexpectedly.

---

## 8. Testing

We ran these tests on December 1, 2026 (Windows 11, Python 3.14) with a script that uses the real app. The open and save windows and the message boxes were simulated by the script, so it could answer them on its own.

| # | Test case | Steps | Expected output | Observed output | Result |
|---|---|---|---|---|---|
| T1 | Load a valid CSV | Start the app with the correct `properties.csv` | All listings load and the city list fills in | All 20 listings shown; city list filled from the CSV | Pass |
| T2 | Missing CSV file | Rename or remove `properties.csv` and start the app | Error message; the app does not crash | Error message shown; the app stayed open | Pass |
| T3 | Invalid or corrupted CSV | Use a CSV with missing columns or bad data | Error message explaining the problem | 17 different invalid files (empty, missing columns, extra values, text in numbers, repeated IDs, etc.) were all rejected with a message | Pass |
| T4 | Search with several filters | Miami, max price $650,000, at least 3 bedrooms | Only matching houses shown; summary updates | Listings 1 and 2 shown, average $517,500. 720 filter combinations matched a manual calculation | Pass |
| T5 | Search with no results | Lowest price and 5+ bedrooms | "No properties match your criteria" | Message shown and the cards were cleared | Pass |
| T6 | Statistics are correct | Compare the app with a manual calculation | Same values | 20 listings, average $415,500, $217.39 per sq ft; also matched by city | Pass |
| T7 | Photo is not distorted | Look at the cards, open View details | The photo keeps its proportions | A 452 x 678 photo was shown as 200 x 300 | Pass |
| T8 | Missing photo | A listing whose photo is not in `images/` | Placeholder image instead of an error | "No photo available" image shown | Pass |
| T9 | Upload a valid photo | View details, Upload Photo, choose a `.jpg` or `.png` | The photo is shown and scaled | Both formats were shown | Pass |
| T10 | Upload an unsupported file | Upload Photo, choose a `.txt` or `.pdf` | Error message | `.txt`, `.pdf` and a fake `.jpg` were rejected; the photo did not change | Pass |
| T11 | Watermark and save | Choose INSPECTED, click Watermark, then Save image | The saved file has the watermark | File saved with the watermark, at the original size | Pass |
| T12 | Export CSV | Search Miami with 3+ bedrooms, then Export CSV | The CSV has only those houses | The file had listings 1 and 2 | Pass |
| T13 | Generate report | Generate Report and choose a folder | Report with filters, statistics, city table and listings | All four parts were in the file | Pass |
| T14 | Cancel a save or open window | Press Cancel in Upload Photo, Save image, Export CSV or Generate Report | Nothing happens | No file, no message, no error | Pass |
| T15 | Favorites are remembered | Star a house, close the app and open it again | The star is still gold | Still marked, and shown with Favorites only | Pass |
| T16 | Import CSV | Import a valid file, then a broken one | The valid file replaces the data; the broken one shows an error | The cards, filters and report used the new data; the broken file showed an error and the data stayed | Pass |

---

## 9. Limitations and future work

- The listings are sample data saved in a file; there is no connection to a real listing service.
- There is no search by address or keyword.
- The cards are always in 3 columns, whatever the size of the window.
- At the smallest window size some sidebar buttons are cut off, so the app is meant to be used maximized.
- Favorites and watermarks are saved by ID, so an imported file that reuses the same IDs shows the same stars and watermarks.
- An uploaded photo is only used in the details window; it does not replace the photo on the card.
- The exports always include every house on screen; you cannot pick individual ones.

Things we would like to add: a map with the location of each house, charts of the price distribution, more than one photo per house, and a database instead of a CSV file.

---

## 10. Team

| Member | What they did |
|---|---|
| Fernando Arguello | Data handling with pandas, image processing with Pillow, file management (export, report, favorites, import), the structure of the program, this README and the testing |
| Diedericks Gadea | The graphical interface (layout and design of the window), choosing the property photos, and the class presentation |

This project was made for the Python Programming course at Keiser University (Fall 2026).
