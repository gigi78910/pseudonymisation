import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

patients = pd.read_csv("data/patients.csv")
patients.columns = patients.columns.str.upper()

print(patients.shape)            # (number of patients, number of columns)
print(patients.columns.tolist()) # all column names
print(patients.head(3).T)        # first 3 patients, one column per line