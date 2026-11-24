import pandas as pd
#Las funciones son generales para que funcionen en caso de que el archivo .csv sea diferente al de las pruebas

REQUIRED_COLUMNS = ["ID", "Address", "City", "Price", "Bedrooms",
                    "Bathrooms", "SqFt", "ImageFileName"]

def validate_columns(df):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing columns: {', '.join(missing)}")


def load_data(path):
    try:
        data = pd.read_csv(path) #Hace que Pandas Lea el .csv
        df = pd.DataFrame(data) #Crea un Data Frame (Tablas tipo base de datos)
    except FileNotFoundError:
        print("File was not found, please try again.")
    return df

def get_cities(file): #Crea una lista con las Ciudades de la DataFrame para meter en los filtros del GUI
    cities = []
    for location in file["City"]:
        if location not in cities: #Para evitar agregar ciudades repetidas
            cities.append(location)
        else:
            continue
    return ["All"] + cities

def get_by_id(file, property_id): #Para filtrar especificamente por ID
    found = file[file["ID"] == property_id]
    if found.empty:
        raise ValueError(f"No property found with id: {property_id}, please try again.") #En caso que no encuentre el ID raises un error
    return found.iloc[0]

def filter_properties(df, max_price=None, city="All", min_beds=None, min_bath=None, min_sqft=None):
    mask = pd.Series(True, index=df.index)   #To filter the properties to connect with the users input

    if max_price is not None:
        mask &= df["Price"] <= max_price
    if city != "All":
        mask &= df["City"] == city
    if min_beds is not None:
        mask &= df["Bedrooms"] >= min_beds
    if min_bath is not None:
        mask &= df["Bathrooms"] >= min_bath
    if min_sqft is not None:
        mask &= df["SqFt"] >= min_sqft

    return df[mask]


def compute_stats(df):
    if df.empty:
        return {
            "count": 0,
            "avg_price": 0.0,
            "avg_price_sqft": 0.0,
            "min_price": 0,
            "max_price": 0,
            "avg_bathrooms": 0,
            "max_bath" : 0,
            "avg_bedrooms" : 0,
            "max_bed": 0,
            "avg_by_city": {}, 
        }
    else:
        return []
