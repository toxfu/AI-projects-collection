import sqlite3 as sql
import json
import os

def create_db(database_name):
    sql_table_query = """
    CREATE TABLE IF NOT EXISTS financial_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE NOT NULL,
        incomes TEXT NOT NULL,
        outcomes TEXT NOT NULL
    );"""
    conn = sql.connect(database_name)
    cur = conn.cursor()
    cur.execute(sql_table_query)
    conn.commit()
    conn.close()

def insert_period(database_name, period, incomes, outcomes):
    conn = sql.connect(database_name)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO financial_data (date, incomes, outcomes) VALUES (?, ?, ?)",
        (period, json.dumps(incomes), json.dumps(outcomes))
    )
    conn.commit()
    conn.close()

def update_row(database_name, period, incomes, outcomes):
    if period.isdigit():
        conn = sql.connect(database_name)
        cur = conn.cursor()
        cur.execute(
            "UPDATE financial_data SET incomes = ?, outcomes = ? WHERE id = ?",
            (json.dumps(incomes), json.dumps(outcomes), period)
        )
        conn.commit()
        conn.close()
        return
    else:
        period = period.split("-")
        if len(period) == 3:
            period = f"{period[0]}-{period[1]}-{period[2]}"
            conn = sql.connect(database_name)
            cur = conn.cursor()
            cur.execute(
                "UPDATE financial_data SET incomes = ?, outcomes = ? WHERE date = ?",
                (json.dumps(incomes), json.dumps(outcomes), period)
            )
            conn.commit()
            conn.close()
            return

def delete_row(database_name, period):
    if period.isdigit():
        conn = sql.connect(database_name)
        cur = conn.cursor()
        cur.execute("DELETE FROM financial_data WHERE id = ?", (period,))
        conn.commit()
        conn.close()
        return
    else:
        period = period.split("-")
        if len(period) == 3:
            period = f"{period[0]}-{period[1]}-{period[2]}"
            conn = sql.connect(database_name)
            cur = conn.cursor()
            cur.execute("DELETE FROM financial_data WHERE date = ?", (period,))
            conn.commit()
            conn.close()
            return

def delete_database(database_name):
    if os.path.exists(database_name):
        os.remove(database_name)
    else:
        print("Database does not exist.")

def get_period(database_name, period):
    conn = sql.connect(database_name)
    cur = conn.cursor()
    # Usamos strftime para agrupar por mes (formato 'YYYY-MM')
    cur.execute("""
    SELECT 
        strftime('%Y-%m', date) AS month,
        json_object(
            'Salary', SUM(json_extract(incomes, '$.Salary')),
            'Blog', SUM(json_extract(incomes, '$.Blog')),
            'Other Income', SUM(json_extract(incomes, '$.Other Income'))
        ) AS combined_incomes,
        json_object(
            'Home', SUM(json_extract(outcomes, '$.Home')),
            'Utilities', SUM(json_extract(outcomes, '$.Utilities')),
            'Groceries', SUM(json_extract(outcomes, '$.Groceries'))
        ) AS combined_outcomes
    FROM financial_data
    WHERE strftime('%Y-%m', date) = ?
    GROUP BY month""", (period,))
    row = cur.fetchone()
    conn.close()
    
    if row:
        month, incomes, outcomes = row
        return {
            "month": month,
            "incomes": json.loads(incomes),
            "outcomes": json.loads(outcomes)
        }
    return None

def fetch_all_periods(database_name):
    conn = sql.connect(database_name)
    cur = conn.cursor()
    # Usamos strftime para obtener el año y el mes
    cur.execute("SELECT DISTINCT strftime('%Y-%m', date) AS month FROM financial_data")
    rows = cur.fetchall()
    conn.close()
    # Convertimos los resultados en una lista de strings
    return [row[0] for row in rows]