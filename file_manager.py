"""
file_manager.py
---------------
File I/O layer of the Real Estate & Property Explorer (see README: "Software Architecture").

Responsibilities (no GUI code here; the GUI opens the file dialogs):
    1. Export the current results to CSV            -> export_results_csv()
    2. Build and write the inspection report (.txt) -> build_report_text(), write_report()
    3. Favorites saved between runs (favorites.txt) -> load_favorites(), save_favorites()
    Default folder / file names for the dialogs     -> OUTPUT_DIR, DEFAULT_CSV_NAME, DEFAULT_REPORT_NAME

Like the other modules, functions raise ValueError with a readable message and
the GUI shows it in a message box.
"""

import os
from datetime import datetime

import data_manager as dm

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DEFAULT_CSV_NAME = "search_results.csv"
DEFAULT_REPORT_NAME = "inspection_report.txt"
FAVORITES_PATH = os.path.join(BASE_DIR, "favorites.txt")  # one favorite property ID per line

REPORT_WIDTH = 78  # characters per line in the .txt report


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def ensure_output_dir():
    """Create the output/ folder if it does not exist and return its path."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return OUTPUT_DIR


def check_extension(path, extension):
    """Raise ValueError if `path` does not end with `extension` (e.g. '.csv')."""
    if not path.lower().endswith(extension):
        raise ValueError(f"Please save the file with the {extension} extension.")


def write_text_file(path, text, encoding="utf-8"):
    """Write text to disk; turn OS errors (file open in Excel, no permission...) into ValueError."""
    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding=encoding, newline="") as file:
            file.write(text)
    except PermissionError:
        raise ValueError(f"The file could not be saved because it is open in another program "
                         f"or the folder is read-only:\n{path}")
    except OSError as error:
        raise ValueError(f"The file could not be saved:\n{error}")
    return path


# ---------------------------------------------------------------------------
# 1. CSV export
# ---------------------------------------------------------------------------
def export_results_csv(df, path):
    """
    Save the listings in `df` (the current search results) as a CSV file with the
    same columns as properties.csv. Raises ValueError if there is nothing to export.
    """
    if df is None or df.empty:
        raise ValueError("There are no listings to export.")
    check_extension(path, ".csv")
    text = df[dm.REQUIRED_COLUMNS].to_csv(index=False, lineterminator="\n")
    # utf-8-sig adds a small marker so Excel shows accents (e.g. "León") correctly
    return write_text_file(path, text, encoding="utf-8-sig")


# ---------------------------------------------------------------------------
# 2. Inspection report (.txt)
# ---------------------------------------------------------------------------
def describe_filters(filters):
    """Turn the filters dict from the GUI into readable lines for the report header."""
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


def build_report_text(df, filters=None, generated_at=None, favorites=None):
    """
    Build the full text of inspection_report.txt for the listings in `df`:
    header + filters used, summary statistics, average price by city, and one
    block per listing (favorites are marked with a star). Raises ValueError if df is empty.
    """
    favorites = favorites or set()
    if df is None or df.empty:
        raise ValueError("There are no listings to include in the report.")

    stats = dm.compute_stats(df)
    city_stats = dm.compute_city_stats(df)
    generated_at = generated_at or datetime.now()

    line = "=" * REPORT_WIDTH
    thin = "-" * REPORT_WIDTH
    out = [
        line,
        "REAL ESTATE & PROPERTY EXPLORER - INSPECTION REPORT".center(REPORT_WIDTH),
        line,
        f"Generated: {generated_at:%Y-%m-%d %H:%M}",
        "",
        "FILTERS USED",
        thin,
        *describe_filters(filters),
        "",
        "SUMMARY STATISTICS",
        thin,
        f"Total listings found:     {stats['count']}",
        f"Average price:            ${stats['avg_price']:,.0f}",
        f"Average price per sq ft:  ${stats['avg_price_sqft']:,.2f}",
        f"Lowest price:             ${stats['min_price']:,.0f}",
        f"Highest price:            ${stats['max_price']:,.0f}",
        f"Average bedrooms:         {stats['avg_bedrooms']:g}",
        f"Average bathrooms:        {stats['avg_bathrooms']:g}",
        "",
        "AVERAGE PRICE BY CITY",
        thin,
        f"{'City':<22}{'Listings':>10}{'Avg price':>18}{'Avg $/sq ft':>16}",
    ]
    for city in city_stats.itertuples(index=False):
        out.append(f"{city.City:<22}{city.Listings:>10}{f'${city.AvgPrice:,.0f}':>18}"
                   f"{f'${city.AvgPriceSqFt:,.2f}':>16}")

    out += ["", f"LISTINGS ({stats['count']})", thin]
    for listing in df.itertuples(index=False):
        price_sqft = listing.Price / listing.SqFt
        out += [
            f"#{listing.ID}  {listing.Address}, {listing.City}"
            + ("   ★ FAVORITE" if listing.ID in favorites else ""),
            f"    Price: ${listing.Price:,.0f}   |   ${price_sqft:,.2f} per sq ft",
            f"    {listing.Bedrooms} bedrooms  |  {listing.Bathrooms:g} bathrooms  |  {listing.SqFt:,} sq ft",
            f"    Photo: {listing.ImageFileName}",
            "",
        ]

    out += [line, "End of report".center(REPORT_WIDTH), line, ""]
    return "\n".join(out)


def write_report(df, path, filters=None, favorites=None):
    """Build the report for `df` and save it as a .txt file. Returns the path."""
    check_extension(path, ".txt")
    return write_text_file(path, build_report_text(df, filters, favorites=favorites))


# ---------------------------------------------------------------------------
# 3. Favorites (persist between runs)
# ---------------------------------------------------------------------------
def load_favorites(path=FAVORITES_PATH):
    """
    Read favorites.txt (one property ID per line) and return a set of ints.
    A missing file means "no favorites yet"; lines that are not numbers are skipped,
    so a hand-edited or damaged file never stops the app from starting.
    """
    if not os.path.exists(path):
        return set()
    favorites = set()
    try:
        with open(path, encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line.isdigit():
                    favorites.add(int(line))
    except OSError:
        return set()
    return favorites


def save_favorites(favorites, path=FAVORITES_PATH):
    """Write the favorite IDs to favorites.txt, one per line, sorted. Raises ValueError on failure."""
    text = "".join(f"{property_id}\n" for property_id in sorted(favorites))
    return write_text_file(path, text)
