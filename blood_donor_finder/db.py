"""MySQL connection helpers."""
import mysql.connector
import pandas as pd
import config


def get_conn():
    return mysql.connector.connect(
        host=config.DB_HOST, port=config.DB_PORT,
        user=config.DB_USER, password=config.DB_PASSWORD,
        database=config.DB_NAME)


def query_df(sql, params=None):
    """Run a SELECT and return the result as a pandas DataFrame."""
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return pd.DataFrame(rows, columns=cols)
    finally:
        conn.close()


def check_connection():
    """Return (True, '') if the database can be reached, else (False, reason)."""
    try:
        get_conn().close()
        return True, ""
    except mysql.connector.Error as e:
        return False, str(e)
