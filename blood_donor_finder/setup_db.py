"""One-time database setup: creates the database, tables and (optionally) sample data.

    python setup_db.py              -> tables + sample data
    python setup_db.py --no-sample  -> tables only
"""
import sys
import mysql.connector
import config


def run_sql_file(cur, path):
    with open(path, encoding="utf-8") as f:
        lines = [ln for ln in f.read().splitlines() if not ln.strip().startswith("--")]
    for statement in "\n".join(lines).split(";"):
        if statement.strip():
            cur.execute(statement)


def main():
    try:
        conn = mysql.connector.connect(host=config.DB_HOST, port=config.DB_PORT,
                                       user=config.DB_USER, password=config.DB_PASSWORD)
    except mysql.connector.Error as e:
        print("Cannot connect to MySQL:", e)
        print("Check DB_HOST, DB_USER and DB_PASSWORD in your .env file.")
        sys.exit(1)
    cur = conn.cursor()
    run_sql_file(cur, "schema.sql")
    print("Database and tables are ready.")
    if "--no-sample" not in sys.argv:
        cur.execute("SELECT COUNT(*) FROM donors")
        if cur.fetchone()[0] == 0:
            run_sql_file(cur, "sample_data.sql")
            print("Synthetic sample data loaded (36 donors, 4 requests).")
        else:
            print("Donors already exist - sample data skipped.")
    conn.commit()
    conn.close()
    print("Done. Now run:  python main.py")


if __name__ == "__main__":
    main()
