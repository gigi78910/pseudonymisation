import duckdb

# Loads the database table into sql
con = duckdb.connect()
con.execute("Create Table patients AS SELECT * FROM  read_csv_auto('data/patients.csv')")

#Group patients by birth date + gender + ZIP and count each group 
# group 1 = patients only with this combination 

query = """
WITH groups AS(
SELECT BIRTHDATE, GENDER, ZIP, COUNT(*) AS group_size
FROM patients
GROUP BY BIRTHDATE, GENDER, ZIP
)
SELECT 
SUM(group_size) AS total_patients, 
SUM(CASE WHEN group_size = 1 THEN 1 ELSE 0 END) AS unique_patients, 
ROUND (100.0 * SUM(CASE WHEN group_size = 1 THEN 1 ELSE 0 END) / SUM(group_size), 1) AS percent_unique
FROM groups
"""

print(con.execute(query).fetchdf())

