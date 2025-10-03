import pandas as pd
import sqlite3

conn = sqlite3.connect("data.db")
df = pd.read_sql_query("SELECT * FROM photo", conn)
df.to_excel("export.xlsx", index=False)
conn.close()

print("Data berhasil diexport ke export.xlsx")
