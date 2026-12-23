import sqlite3
import pandas as pd

DB = "data/internships.db"
with sqlite3.connect(DB) as c:  # the CSV is the editable master copy
    pd.read_csv("data/internships.csv", dtype=str).fillna("").to_sql("internships", c, if_exists="replace", index=False)

def rows(open_only=False):
    where = "WHERE deadline = '' OR deadline >= date('now')" if open_only else ""
    with sqlite3.connect(DB) as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute(f"SELECT * FROM internships {where} ORDER BY last_checked = ''")]
