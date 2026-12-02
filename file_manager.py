"""
Course: Python Programming
File: file_manager.py
Made by: Fernando Arguello, Diedericks Gadea
Date Creation: 11/27/2026
Latest Update: 12/01/2026
Description: File layer: exports CSV and the inspection report, and saves favorites and watermarks between runs.
"""

import json
import os
from datetime import datetime

import data_manager as dm

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")  # the save dialogs start here
FAVORITES_PATH = os.path.join(BASE_DIR, "favorites.txt")    # one property ID per line
WATERMARKS_PATH = os.path.join(BASE_DIR, "watermarks.json")  # {property ID: watermark text}
DEFAULT_CSV_NAME = "search_results.csv"
DEFAULT_REPORT_NAME = "inspection_report.txt"
REPORT_WIDTH = 78  # characters per line of the report


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def ensure_output_dir():
    """Create the output folder if it does not exist yet and return its path."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return OUTPUT_DIR


def check_extension(path, extension):
    """Raise ValueError if the file name does not end with the extension (e.g. '.csv')."""
    if not path.lower().endswith(extension):
        raise ValueError(f"Please save the file with the {extension} extension.")


def write_text_file(path, text, encoding="utf-8"):
    """Write text to a file. Every problem comes out as a ValueError with a readable message."""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding=encoding, newline="") as file:
            file.write(text)
    except PermissionError:  # most common case: the file is open in Excel
        raise ValueError(f"The file could not be saved because it is open in another program "
                         f"or the folder is read-only:\n{path}")
    except OSError as error:
        raise ValueError(f"The file could not be saved:\n{error}")
    return path


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
def export_results_csv(df, path):
    """Save the listings of df as a CSV with the same columns as properties.csv."""
    if df is None or df.empty:
        raise ValueError("There are no listings to export.")
    check_extension(path, ".csv")
    text = df[dm.REQUIRED_COLUMNS].to_csv(index=False, lineterminator="\n")
    # utf-8-sig puts a small mark at the start so Excel shows accents (e.g. "Leon") correctly
    return write_text_file(path, text, encoding="utf-8-sig")


# ---------------------------------------------------------------------------
# Inspection report (.txt)
# ---------------------------------------------------------------------------
def describe_filters(filters):
    """Readable lines about the filters of the last search (for the report)."""
    if not filters:
        return ["None (all listings)"]

    def at_least(value):
        return "Any" if value is None else f"{value:g} or more"

    max_price = filters.get("max_price")
    lines = [
        f"City:              {filters.get('city') or dm.ALL_CITIES}",
        f"Max price:         {'Any' if max_price is None else f'${max_price:,.0f}'}",
        f"Minimum bedrooms:  {at_least(filters.get('min_beds'))}",
        f"Minimum bathrooms: {at_least(filters.get('min_bath'))}",
    ]
    if filters.get("favorites_only"):
        lines.append("Favorites only:    Yes")
    return lines


def build_report_text(df, filters=None, favorites=None):
    """The full text of the report: filters, statistics, city table and every listing."""
    if df is None or df.empty:
        raise ValueError("There are no listings to include in the report.")
    favorites = favorites or set()
    stats = dm.compute_stats(df)
    thick, thin = "=" * REPORT_WIDTH, "-" * REPORT_WIDTH

    lines = [
        thick,
        "REAL ESTATE & PROPERTY EXPLORER - INSPECTION REPORT".center(REPORT_WIDTH),
        thick,
        f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
        "", "FILTERS USED", thin, *describe_filters(filters),
        "", "SUMMARY STATISTICS", thin,
        f"Total listings found:     {stats['count']}",
        f"Average price:            ${stats['avg_price']:,.0f}",
        f"Average price per sq ft:  ${stats['avg_price_sqft']:,.2f}",
        f"Lowest price:             ${stats['min_price']:,.0f}",
        f"Highest price:            ${stats['max_price']:,.0f}",
        f"Average bedrooms:         {stats['avg_bedrooms']:g}",
        f"Average bathrooms:        {stats['avg_bathrooms']:g}",
        "", "AVERAGE PRICE BY CITY", thin,
        f"{'City':<22}{'Listings':>10}{'Avg price':>18}{'Avg $/sq ft':>16}",
    ]
    for city in dm.compute_city_stats(df).itertuples(index=False):
        lines.append(f"{city.City:<22}{city.Listings:>10}{f'${city.AvgPrice:,.0f}':>18}"
                     f"{f'${city.AvgPriceSqFt:,.2f}':>16}")

    lines += ["", f"LISTINGS ({stats['count']})", thin]
    for house in df.itertuples(index=False):
        star = "   ★ FAVORITE" if house.ID in favorites else ""
        lines += [
            f"#{house.ID}  {house.Address}, {house.City}{star}",
            f"    Price: ${house.Price:,.0f}   |   ${house.Price / house.SqFt:,.2f} per sq ft",
            f"    {house.Bedrooms} bedrooms  |  {house.Bathrooms:g} bathrooms  |  {house.SqFt:,} sq ft",
            f"    Photo: {house.ImageFileName}",
            "",
        ]

    lines += [thick, "End of report".center(REPORT_WIDTH), thick, ""]
    return "\n".join(lines)


def write_report(df, path, filters=None, favorites=None):
    """Build the report and save it as a .txt file."""
    check_extension(path, ".txt")
    return write_text_file(path, build_report_text(df, filters, favorites))


# ---------------------------------------------------------------------------
# Favorites and watermarks (they are still there after closing the app)
# ---------------------------------------------------------------------------
def load_favorites(path=FAVORITES_PATH):
    """Set of favorite IDs. No file (or an unreadable one) just means no favorites."""
    try:
        with open(path, encoding="utf-8") as file:
            return {int(line) for line in file if line.strip().isdigit()}  # skips damaged lines
    except OSError:
        return set()


def save_favorites(favorites, path=FAVORITES_PATH):
    """Write the favorite IDs, one per line."""
    return write_text_file(path, "".join(f"{pid}\n" for pid in sorted(favorites)))


def load_watermarks(path=WATERMARKS_PATH):
    """Dictionary {property ID: text}. A missing or damaged file means no watermarks."""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        return {int(pid): str(text) for pid, text in data.items() if str(text).strip()}
    except (OSError, ValueError, AttributeError):
        return {}


def save_watermarks(watermarks, path=WATERMARKS_PATH):
    """Write the watermarks to a JSON file. We only save the text, never the edited photo."""
    return write_text_file(path, json.dumps(watermarks, indent=2, sort_keys=True))
