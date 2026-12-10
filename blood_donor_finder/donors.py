"""Donor management: register, update, search, list."""
import mysql.connector
import pandas as pd

import config
from db import get_conn, query_df
from ui import banner, print_table
from validators import (ask_text, ask_int, ask_blood_group, ask_phone,
                        ask_yes_no, ask_date, ask_city)


def _next_code(cur):
    cur.execute("SELECT COALESCE(MAX(donor_id), 0) + 1 AS n FROM donors")
    return f"DON{cur.fetchone()['n']:03d}"


def register_donor():
    banner("REGISTER DONOR (use dummy data only)")
    code = ask_text("Donor code (press Enter for automatic): ", allow_blank=True).upper()
    age = ask_int(f"Age ({config.MIN_AGE}-{config.MAX_AGE}): ", config.MIN_AGE, config.MAX_AGE)
    city = ask_city()
    group = ask_blood_group()
    contact = ask_phone()
    last = ask_date("Last donation date YYYY-MM-DD (Enter if never donated): ", allow_blank=True)
    consent = "YES" if ask_yes_no("Donor has given consent to be contacted?") else "NO"

    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        if not code:
            code = _next_code(cur)
        cur.execute(
            "INSERT INTO donors(donor_code, age, city, blood_group, contact_no, "
            "last_donation_date, available, consent_given) "
            "VALUES (%s,%s,%s,%s,%s,%s,'YES',%s)",
            (code, age, city, group, contact, last, consent))
        conn.commit()
        print(f"\n[SUCCESS] Donor {code} registered ({group}, {city}).")
    except mysql.connector.IntegrityError:
        conn.rollback()
        print(f"\n[ERROR] Donor code {code} already exists. Nothing was saved.")
    finally:
        conn.close()


def _fetch_donor(cur, code):
    cur.execute("SELECT * FROM donors WHERE donor_code=%s", (code,))
    return cur.fetchone()


def update_donor():
    banner("UPDATE DONOR")
    code = ask_text("Donor code: ").upper()
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        donor = _fetch_donor(cur, code)
        if not donor:
            print("  No donor found with that code.")
            return
        print(f"  {donor['donor_code']} | {donor['blood_group']} | {donor['city']} | "
              f"available={donor['available']} | consent={donor['consent_given']}")
        print("  1. Toggle availability   2. Change contact number")
        print("  3. Change city           4. Change consent")
        choice = ask_int("  Choose (1-4): ", 1, 4)
        if choice == 1:
            new = "NO" if donor["available"] == "YES" else "YES"
            cur.execute("UPDATE donors SET available=%s WHERE donor_code=%s", (new, code))
        elif choice == 2:
            cur.execute("UPDATE donors SET contact_no=%s WHERE donor_code=%s",
                        (ask_phone(), code))
        elif choice == 3:
            cur.execute("UPDATE donors SET city=%s WHERE donor_code=%s",
                        (ask_city(), code))
        else:
            new = "YES" if ask_yes_no("  Consent given?") else "NO"
            cur.execute("UPDATE donors SET consent_given=%s WHERE donor_code=%s", (new, code))
        conn.commit()
        print("  [SUCCESS] Donor updated.")
    finally:
        conn.close()


def search_donors():
    banner("SEARCH DONORS (available + consented)")
    group = ask_blood_group()
    city = ask_city("City (press Enter for all cities): ", allow_blank=True)
    sql = ("SELECT donor_code, blood_group, city, contact_no, last_donation_date, "
           "DATEDIFF(CURDATE(), last_donation_date) AS days_since_last "
           "FROM donors WHERE blood_group=%s AND available='YES' AND consent_given='YES'")
    params = [group]
    if city:
        sql += " AND city=%s"
        params.append(city)
    df = query_df(sql + " ORDER BY donor_code", params)
    if not df.empty:
        df["eligible_now"] = ((df["days_since_last"].isna()) |
                              (df["days_since_last"] >= config.MIN_GAP_DAYS)).map(
            {True: "YES", False: "NO"})
    print_table(df)
    print(f"\n  {len(df)} donor(s) found.")


def list_all_donors():
    banner("ALL DONORS")
    df = query_df("SELECT donor_code, age, city, blood_group, contact_no, "
                  "last_donation_date, available, consent_given "
                  "FROM donors ORDER BY donor_id")
    print_table(df)
    print(f"\n  Total donors: {len(df)}")
