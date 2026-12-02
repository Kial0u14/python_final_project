"""
Course: Python Programming
File: data_manager.py
Made by: Fernando Arguello, Diedrick Gadea
Date Creation: 11/15/2026
Latest Update: 12/01/2026
Description: Data layer (pandas): loads and validates properties.csv, filters listings and computes the statistics.
"""

import os

import pandas as pd

# Everything here works with any CSV that has the same columns (we also use it for Import CSV).

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "properties.csv")

REQUIRED_COLUMNS = ["ID", "Address", "City", "Price", "Bedrooms",
                    "Bathrooms", "SqFt", "ImageFileName"]
NUMERIC_COLUMNS = ["ID", "Price", "Bedrooms", "Bathrooms", "SqFt"]  # these must be real numbers
ALL_CITIES = "All"  # the "no city filter" option of the dropdown


# ---------------------------------------------------------------------------
# Loading and validation
# ---------------------------------------------------------------------------
def load_data(path=DEFAULT_CSV_PATH):
    """Read the CSV into a DataFrame. Any problem comes out as FileNotFoundError or ValueError."""
    # The GUI only has to catch those two and show the message, so we translate every error here.
    try:
        return clean_data(pd.read_csv(path))
    except FileNotFoundError:
        raise FileNotFoundError(f"The data file was not found:\n{path}")
    except pd.errors.EmptyDataError:
        raise ValueError("The data file is empty.")
    except pd.errors.ParserError:
        raise ValueError("The data file is corrupted: check for rows with extra values "
                         "or unclosed quotes.")
    except UnicodeDecodeError:
        raise ValueError("The file is not a readable text CSV (save it as 'CSV UTF-8').")
    except OSError as error:  # e.g. the path is a folder, or we have no permission
        raise ValueError(f"The data file could not be opened:\n{error}")
    except (TypeError, KeyError, AttributeError, OverflowError) as error:
        raise ValueError(f"The data file has an unexpected format:\n{error}")


def import_csv(path):
    """Same as load_data, but for a file the user picked (so we also check the extension)."""
    if not str(path).lower().endswith(".csv"):
        raise ValueError("Please choose a .csv file.")
    return load_data(path)


def clean_data(df):
    """Check the table we just read and give every column its right type."""
    if df.empty:
        raise ValueError("The data file has no property listings.")

    # If the first rows have extra values, pandas uses them as row labels instead of failing.
    if not df.index.equals(pd.RangeIndex(len(df))):
        raise ValueError("The data file is corrupted: some rows have more values than the header.")

    df.columns = df.columns.str.strip()  # " City" -> "City"
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing columns: {', '.join(missing)}")
    if df.columns.duplicated().any():
        raise ValueError("The CSV has repeated column names.")

    # Text in a number column becomes NaN here, and the check below catches it.
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    numbers = df[NUMERIC_COLUMNS]
    check_rows(numbers.isna().any(axis=1) | numbers.isin([float("inf"), float("-inf")]).any(axis=1),
               "Invalid or missing numeric values")
    check_rows((df["Price"] <= 0) | (df["SqFt"] < 1), "Price and SqFt must be greater than zero")
    check_rows((df[["ID", "Bedrooms", "Bathrooms"]] < 0).any(axis=1),
               "ID, Bedrooms and Bathrooms cannot be negative")
    # "% 1" is the decimal part: bathrooms can be 2.5, but IDs and bedrooms cannot
    check_rows((df[["ID", "Bedrooms"]] % 1 != 0).any(axis=1), "ID and Bedrooms must be whole numbers")

    for col in ["Address", "City", "ImageFileName"]:
        df[col] = df[col].fillna("").astype(str).str.strip()  # an empty cell becomes ""
    check_rows((df["Address"] == "") | (df["City"] == ""), "Missing address or city")

    df[["ID", "Bedrooms", "SqFt"]] = df[["ID", "Bedrooms", "SqFt"]].astype(int)
    check_rows(df["ID"].duplicated(), "Repeated ID")
    return df


def check_rows(bad, message):
    """Raise ValueError listing the CSV rows where the True/False column `bad` is True."""
    if bad.any():
        rows = ", ".join(str(i + 2) for i in bad[bad].index)  # +2: the header line and 0-based index
        raise ValueError(f"{message} in CSV row(s): {rows}")


# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
def get_cities(df):
    """'All' plus every city once, in alphabetical order (the dropdown values)."""
    return [ALL_CITIES] + sorted(df["City"].unique())


def filter_properties(df, max_price=None, city=ALL_CITIES, min_beds=None, min_bath=None):
    """Keep the rows that meet ALL the filters. A filter set to None is ignored."""
    mask = pd.Series(True, index=df.index)  # starts with every row selected, each filter removes some

    if max_price is not None:
        mask &= df["Price"] <= max_price
    if city and city != ALL_CITIES:
        mask &= df["City"] == city
    if min_beds is not None:
        mask &= df["Bedrooms"] >= min_beds
    if min_bath is not None:
        mask &= df["Bathrooms"] >= min_bath

    return df[mask].reset_index(drop=True)


def filter_favorites(df, favorite_ids):
    """Keep only the listings whose ID is in favorite_ids."""
    return df[df["ID"].isin(favorite_ids)].reset_index(drop=True)


def parse_search_inputs(max_price_text, min_beds_text=""):
    """Turn typed text into (max_price, min_beds). The GUI does not use it (it has a slider)."""
    try:
        max_price = float(str(max_price_text).strip().replace(",", "").replace("$", ""))
    except ValueError:  # also covers the empty text
        raise ValueError("Please enter a valid price.")
    if max_price < 0:
        raise ValueError("Price cannot be negative.")

    try:
        min_beds = int(str(min_beds_text).strip() or 0)  # empty means no minimum
    except ValueError:
        raise ValueError("Bedrooms must be a whole number.")
    if min_beds < 0:
        raise ValueError("Bedrooms cannot be negative.")
    return max_price, min_beds


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------
STAT_KEYS = ["count", "avg_price", "avg_price_sqft", "min_price", "max_price",
             "avg_bedrooms", "avg_bathrooms"]


def compute_stats(df):
    """Summary numbers of the listings in df (all zeros when there are none)."""
    if df.empty:
        return dict.fromkeys(STAT_KEYS, 0)

    price_per_sqft = df["Price"] / df["SqFt"]  # one value per house
    return {
        "count": len(df),
        "avg_price": round(float(df["Price"].mean()), 2),
        "avg_price_sqft": round(float(price_per_sqft.mean()), 2),  # average of the per-house values
        "min_price": float(df["Price"].min()),
        "max_price": float(df["Price"].max()),
        "avg_bedrooms": round(float(df["Bedrooms"].mean()), 2),
        "avg_bathrooms": round(float(df["Bathrooms"].mean()), 2),
    }


def compute_city_stats(df):
    """One row per city with the number of listings and the average price and price per sq ft."""
    columns = ["City", "Listings", "AvgPrice", "AvgPriceSqFt"]
    if df.empty:
        return pd.DataFrame(columns=columns)

    # groupby splits the table by city, then agg calculates each column for every group
    cities = df.assign(PriceSqFt=df["Price"] / df["SqFt"]).groupby("City").agg(
        Listings=("ID", "count"), AvgPrice=("Price", "mean"), AvgPriceSqFt=("PriceSqFt", "mean"))
    return cities.round(2).reset_index()[columns]


def compute_property_stats(df, property_id):
    """One listing compared with its city and with the whole dataset (for the details popup)."""
    listing = get_by_id(df, property_id)
    price, sqft = float(listing["Price"]), int(listing["SqFt"])

    same_city = df[df["City"] == listing["City"]]
    city_avg_price = float(same_city["Price"].mean())
    city_avg_sqft = float((same_city["Price"] / same_city["SqFt"]).mean())

    return {
        "id": int(listing["ID"]),
        "address": listing["Address"],
        "city": listing["City"],
        "price": price,
        "bedrooms": int(listing["Bedrooms"]),
        "bathrooms": float(listing["Bathrooms"]),
        "sqft": sqft,
        "image": listing["ImageFileName"],
        "price_per_sqft": round(price / sqft, 2),
        "city_avg_price": round(city_avg_price, 2),
        "city_avg_price_sqft": round(city_avg_sqft, 2),
        "city_listings": len(same_city),
        "diff_vs_city_pct": round((price - city_avg_price) / city_avg_price * 100, 1),
        "price_rank": int((df["Price"] < price).sum()) + 1,  # 1 = cheapest; equal prices share the rank
        "total_listings": len(df),
    }


def get_by_id(df, property_id):
    """Return the row (a Series) of one listing, or raise ValueError if it does not exist."""
    try:
        property_id = int(property_id)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid property id: {property_id}")

    found = df[df["ID"] == property_id]
    if found.empty:
        raise ValueError(f"No property found with id: {property_id}, please try again.")
    return found.iloc[0]
