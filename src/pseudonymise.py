import hashlib
import hmac
import os

import pandas as pd
from dotenv import load_dotenv

# Load the secret key from .env (this file never goes on GitHub)
load_dotenv()
SECRET_KEY = os.environ["PSEUDO_KEY"].encode()

# Read ZIP as text so leading zeros (e.g. 02135) aren't lost
patients = pd.read_csv("data/patients.csv", dtype={"ZIP": str})
patients.columns = patients.columns.str.upper()

# 1. Delete the direct identifiers
direct_identifiers = ["SSN", "DRIVERS", "PASSPORT", "PREFIX", "FIRST", "LAST",
                      "SUFFIX", "MAIDEN", "ADDRESS", "LAT", "LON", "CITY", "BIRTHPLACE"]
patients = patients.drop(columns=direct_identifiers)

# 2. Replace the patient ID with a keyed hash.
#    The same ID always gives the same code, so records still link up,
#    but nobody can work back to the real ID without the secret key.
def keyed_hash(value):
    return hmac.new(SECRET_KEY, str(value).encode(), hashlib.sha256).hexdigest()[:16]

patients["ID"] = patients["ID"].apply(keyed_hash)

# 3. Turn date of birth into a 10-year age band
birth = pd.to_datetime(patients["BIRTHDATE"])
death = pd.to_datetime(patients["DEATHDATE"])
end = death.fillna(pd.Timestamp.today())        # age at death, or age today
age = ((end - birth).dt.days // 365.25).astype(int)

bands = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 200]
labels = ["0-9", "10-19", "20-29", "30-39", "40-49",
          "50-59", "60-69", "70-79", "80-89", "90+"]
patients["AGE_BAND"] = pd.cut(age, bins=bands, labels=labels, right=False)

# 4. Keep only the year of death
patients["DEATH_YEAR"] = death.dt.year.astype("Int64")

# 5. Cut ZIP codes to the first 3 digits (like a UK postcode district)
patients["ZIP3"] = patients["ZIP"].str[:3]

# Remove the original precise columns
patients = patients.drop(columns=["BIRTHDATE", "DEATHDATE", "ZIP"])

# Save the result
patients.to_csv("outputs/patients_pseudonymised.csv", index=False)

print("Columns now:", patients.columns.tolist())
print(patients.head(3).T)