"""Same cleaning and feature code as the notebook."""
import numpy as np
import pandas as pd

LETTER_YEARS = dict(zip("ABCDEFGHJKLMNPRSTVWXY", [1983,1984,1985,1986,1987,1988,1989,1990,1991,1992,1993,1994,1995,1996,1997,1998,1999,1999,2000,2000,2001]))
def year_from_reg(code):
    """UK registration identifier -> year (NaN if unrecognised)."""
    if pd.isna(code): return np.nan
    code = str(code)
    if code.isdigit() and len(code) == 2:
        n = int(code)
        year = 2000 + n if n < 50 else 1950 + n
        return year if 2001 <= year <= 2020 else np.nan
    return LETTER_YEARS.get(code, np.nan)

def clean(df):
    """Fixed, row-wise rules only (nothing is learned from the data), so safe before splitting."""
    df = df.copy()
    bad_year = (df.year_of_registration < 1900) | (df.year_of_registration > 2020)
    df.loc[bad_year, "year_of_registration"] = np.nan
    from_reg = df.reg_code.map(year_from_reg).astype(float)
    df["year_of_registration"] = df.year_of_registration.fillna(from_reg)
    new = (df.vehicle_condition == "NEW") & df.year_of_registration.isna()
    df.loc[new, "year_of_registration"] = 2020
    df.loc[new & df.mileage.isna(), "mileage"] = 0
    df.loc[df.mileage > 500_000, "mileage"] = np.nan
    return df

REF_YEAR = 2020   # year the adverts were collected
NUM = ["age", "mileage", "miles_per_year", "is_new", "crossover"]
HIGH = ["standard_make", "make_model"]
LOW = ["standard_colour", "body_type", "fuel_type"]
FEATURES = NUM + HIGH + LOW

def engineer(df):
    X = pd.DataFrame(index=df.index)
    X["age"] = REF_YEAR - df.year_of_registration
    X["mileage"] = df.mileage
    X["miles_per_year"] = df.mileage / (X.age + 1)
    X["is_new"] = (df.vehicle_condition == "NEW").astype(int)
    X["crossover"] = df.crossover_car_and_van.astype(int)
    X["standard_make"] = df.standard_make.astype(object)
    X["make_model"] = (df.standard_make + " " + df.standard_model).astype(object)
    for c in LOW:
        X[c] = df[c].astype(object).where(df[c].notna(), "Unknown")
    return X[FEATURES]

