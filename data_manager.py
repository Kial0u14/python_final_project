import os

import pandas as pd

# Las funciones son generales para que funcionen en caso de que el archivo .csv sea diferente al de las pruebas

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "properties.csv")

REQUIRED_COLUMNS = ["ID", "Address", "City", "Price", "Bedrooms",
                    "Bathrooms", "SqFt", "ImageFileName"]

# Columns that must contain numbers (README: "Dataset Format")
NUMERIC_COLUMNS = ["ID", "Price", "Bedrooms", "Bathrooms", "SqFt"]

ALL_CITIES = "All"


# ---------------------------------------------------------------------------
# 1. Loading & validation
# ---------------------------------------------------------------------------
def validate_columns(df):
    """Raise ValueError if any of the required columns is missing."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing columns: {', '.join(missing)}")


def load_data(path=DEFAULT_CSV_PATH):
    """
    Read the CSV into a DataFrame and make sure it is usable.

    Raises:
        FileNotFoundError -> the file does not exist (test T2)
        ValueError        -> empty, unreadable, missing columns or bad numbers (test T3)
    """
    try:
        df = pd.read_csv(path)  # Hace que Pandas lea el .csv y crea la DataFrame
    except FileNotFoundError:
        raise FileNotFoundError(f"The data file was not found:\n{path}")
    except pd.errors.EmptyDataError:
        raise ValueError("The data file is empty.")
    except pd.errors.ParserError:
        raise ValueError("The data file is corrupted and could not be read.")

    if df.empty:
        raise ValueError("The data file has no property listings.")

    df.columns = df.columns.str.strip()  # " City" -> "City"
    validate_columns(df)

    # Convert numeric columns; anything that is not a number becomes NaN
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    bad_rows = df[df[NUMERIC_COLUMNS].isna().any(axis=1)]
    if not bad_rows.empty:
        rows = ", ".join(str(i + 2) for i in bad_rows.index)  # +2 = header + 0-index
        raise ValueError(f"Invalid or missing numeric values in CSV row(s): {rows}")

    # Clean text columns
    for col in ["Address", "City", "ImageFileName"]:
        df[col] = df[col].astype(str).str.strip()

    df["ID"] = df["ID"].astype(int)
    df["Bedrooms"] = df["Bedrooms"].astype(int)
    df["SqFt"] = df["SqFt"].astype(int)

    return df


# ---------------------------------------------------------------------------
# 2. City dropdown
# ---------------------------------------------------------------------------
def get_cities(df):
    """Return ["All", <unique cities in alphabetical order>] for the GUI dropdown."""
    cities = sorted(df["City"].dropna().unique())  # unique() evita ciudades repetidas
    return [ALL_CITIES] + list(cities)


# ---------------------------------------------------------------------------
# 3. Input validation (README pseudocode: "Validate before processing")
# ---------------------------------------------------------------------------
def parse_search_inputs(max_price_text, min_beds_text=""):
    """
    Turn the raw text typed by the user into numbers.

    max_price is required; min_beds is optional (empty -> 0).
    Returns (max_price: float, min_beds: int).
    Raises ValueError with the message the GUI should show (tests T5, T6).
    """
    price_text = str(max_price_text).strip().replace(",", "").replace("$", "")
    if price_text == "":
        raise ValueError("Please enter a valid price.")
    try:
        max_price = float(price_text)
    except ValueError:
        raise ValueError("Please enter a valid price.")
    if max_price < 0:
        raise ValueError("Price cannot be negative.")

    beds_text = str(min_beds_text).strip()
    if beds_text == "":
        min_beds = 0
    else:
        try:
            min_beds = int(beds_text)
        except ValueError:
            raise ValueError("Bedrooms must be a whole number.")
        if min_beds < 0:
            raise ValueError("Bedrooms cannot be negative.")

    return max_price, min_beds


# ---------------------------------------------------------------------------
# 4. Filtering
# ---------------------------------------------------------------------------
def filter_properties(df, max_price=None, city=ALL_CITIES, min_beds=None,
                      min_bath=None, min_sqft=None):
    """
    Apply all filters at the same time (multi-condition boolean mask).

    Core filters from the README: max_price, city, min_beds.
    min_bath and min_sqft are optional extras (ignored when None).
    Returns a new DataFrame (may be empty -> GUI shows "No properties found").
    """
    mask = pd.Series(True, index=df.index)  # Empieza con todo True y se va reduciendo

    if max_price is not None:
        mask &= df["Price"] <= max_price
    if city and city != ALL_CITIES:
        mask &= df["City"] == city
    if min_beds is not None:
        mask &= df["Bedrooms"] >= min_beds
    if min_bath is not None:
        mask &= df["Bathrooms"] >= min_bath
    if min_sqft is not None:
        mask &= df["SqFt"] >= min_sqft

    return df[mask].reset_index(drop=True)


def filter_favorites(df, favorite_ids):
    """Keep only the listings whose ID is in favorite_ids (used by 'Favorites only')."""
    return df[df["ID"].isin(favorite_ids)].reset_index(drop=True)


# ---------------------------------------------------------------------------
# 5. Sorting (README: "Results appear in a sortable table")
# ---------------------------------------------------------------------------
def sort_properties(df, column="Price", ascending=True):
    """Return the DataFrame sorted by one column (e.g. when a table header is clicked)."""
    if column not in df.columns:
        raise ValueError(f"Cannot sort by unknown column: {column}")
    return df.sort_values(by=column, ascending=ascending).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 6. Statistics (README: "Analytics")
# ---------------------------------------------------------------------------
def compute_stats(df):
    """
    Summary statistics for the current (filtered) results.

    Keys required by the README: count, avg_price, avg_price_sqft, avg_by_city.
    Extra keys are included for the stats panel / inspection report.
    """
    if df.empty:
        return {
            "count": 0,
            "avg_price": 0.0,
            "avg_price_sqft": 0.0,
            "min_price": 0.0,
            "max_price": 0.0,
            "avg_bedrooms": 0.0,
            "max_bed": 0,
            "avg_bathrooms": 0.0,
            "max_bath": 0.0,
            "avg_by_city": {},
        }

    price_per_sqft = df["Price"] / df["SqFt"]  # precio por pie cuadrado de cada casa
    avg_by_city = df.groupby("City")["Price"].mean().round(2).to_dict()

    return {
        "count": int(len(df)),
        "avg_price": round(float(df["Price"].mean()), 2),
        "avg_price_sqft": round(float(price_per_sqft.mean()), 2),
        "min_price": float(df["Price"].min()),
        "max_price": float(df["Price"].max()),
        "avg_bedrooms": round(float(df["Bedrooms"].mean()), 2),
        "max_bed": int(df["Bedrooms"].max()),
        "avg_bathrooms": round(float(df["Bathrooms"].mean()), 2),
        "max_bath": float(df["Bathrooms"].max()),
        "avg_by_city": avg_by_city,
    }


def compute_city_stats(df):
    """
    One row per city for the "Average price by city" table (README: Analytics).
    Columns: City, Listings, AvgPrice, AvgPriceSqFt. Returns an empty DataFrame if df is empty.
    """
    columns = ["City", "Listings", "AvgPrice", "AvgPriceSqFt"]
    if df.empty:
        return pd.DataFrame(columns=columns)

    data = df.assign(PriceSqFt=df["Price"] / df["SqFt"])
    city_stats = data.groupby("City").agg(
        Listings=("ID", "count"),
        AvgPrice=("Price", "mean"),
        AvgPriceSqFt=("PriceSqFt", "mean"),
    ).round(2).reset_index()
    return city_stats[columns]


def compute_property_stats(df, property_id):
    """
    Statistics for ONE listing, compared against the rest of the dataset.
    df should be the full dataset so the comparison uses the whole market.

    Returns a dict with the listing's own values plus:
        price_per_sqft, city_avg_price, city_avg_price_sqft, city_listings,
        diff_vs_city_pct (+ = more expensive than the city average),
        price_rank (1 = cheapest) and total_listings.
    """
    listing = get_by_id(df, property_id)

    city_df = df[df["City"] == listing["City"]]
    city_avg_price = float(city_df["Price"].mean())
    city_avg_sqft = float((city_df["Price"] / city_df["SqFt"]).mean())

    # rank(method="min"): houses with the same price share the same position
    price_rank = int(df["Price"].rank(method="min")[df["ID"] == listing["ID"]].iloc[0])

    return {
        "id": int(listing["ID"]),
        "address": listing["Address"],
        "city": listing["City"],
        "price": float(listing["Price"]),
        "bedrooms": int(listing["Bedrooms"]),
        "bathrooms": float(listing["Bathrooms"]),
        "sqft": int(listing["SqFt"]),
        "image": listing["ImageFileName"],
        "price_per_sqft": round(float(listing["Price"]) / int(listing["SqFt"]), 2),
        "city_avg_price": round(city_avg_price, 2),
        "city_avg_price_sqft": round(city_avg_sqft, 2),
        "city_listings": int(len(city_df)),
        "diff_vs_city_pct": round((float(listing["Price"]) - city_avg_price) / city_avg_price * 100, 1),
        "price_rank": price_rank,
        "total_listings": int(len(df)),
    }


# ---------------------------------------------------------------------------
# 7. Single listing lookup
# ---------------------------------------------------------------------------
def get_by_id(df, property_id):
    """Return one listing (pandas Series) by ID, e.g. when the user clicks a table row."""
    try:
        property_id = int(property_id)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid property id: {property_id}")

    found = df[df["ID"] == property_id]
    if found.empty:
        raise ValueError(f"No property found with id: {property_id}, please try again.")
    return found.iloc[0]
