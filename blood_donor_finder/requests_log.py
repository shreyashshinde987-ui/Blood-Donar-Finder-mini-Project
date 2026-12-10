"""Emergency requests and donation recording."""
from datetime import date

import config
from db import get_conn, query_df
from ui import banner, print_table
from validators import (ask_text, ask_int, ask_optional_int, ask_blood_group,
                        ask_city, ask_yes_no)

STATUSES = ("OPEN", "FULFILLED", "CANCELLED")


def log_request(patient_code, group, city, units):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO requests(request_date, patient_code, blood_group, city, units_needed) "
            "VALUES (%s,%s,%s,%s,%s)", (date.today(), patient_code, group, city, units))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def log_request_menu():
    banner("LOG EMERGENCY REQUEST")
    patient = ask_text("Patient code (dummy, e.g. PAT001): ").upper()
    group = ask_blood_group("Blood group needed: ")
    city = ask_city()
    units = ask_int("Units needed: ", 1, 20)
    rid = log_request(patient, group, city, units)
    print(f"\n[SUCCESS] Request #{rid} logged as OPEN.")


def view_requests():
    banner("EMERGENCY REQUESTS")
    print("  1. All   2. Open only   3. Fulfilled   4. Cancelled")
    choice = ask_int("  Choose (1-4): ", 1, 4)
    sql = ("SELECT request_id, request_date, patient_code, blood_group, city, "
           "units_needed, units_received, status FROM requests")
    params = []
    if choice > 1:
        sql += " WHERE status=%s"
        params.append(("OPEN", "FULFILLED", "CANCELLED")[choice - 2])
    print_table(query_df(sql + " ORDER BY request_id DESC", params))


def cancel_request():
    banner("CANCEL REQUEST")
    rid = ask_int("Request id: ", 1)
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT status FROM requests WHERE request_id=%s", (rid,))
        row = cur.fetchone()
        if not row:
            print("  No such request.")
        elif row["status"] != "OPEN":
            print(f"  Request is already {row['status']}.")
        else:
            cur.execute("UPDATE requests SET status='CANCELLED' WHERE request_id=%s", (rid,))
            conn.commit()
            print("  [SUCCESS] Request cancelled.")
    finally:
        conn.close()


def record_donation():
    banner("RECORD A DONATION")
    code = ask_text("Donor code: ").upper()
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM donors WHERE donor_code=%s FOR UPDATE", (code,))
        donor = cur.fetchone()
        if not donor:
            print("  No donor found with that code.")
            return
        if donor["consent_given"] != "YES":
            print("  Donor has not given consent. Cannot record.")
            return
        last = donor["last_donation_date"]
        if last is not None:
            days = (date.today() - last).days
            if days < config.MIN_GAP_DAYS:
                print(f"  Not eligible yet: last donation was {days} days ago "
                      f"(minimum gap {config.MIN_GAP_DAYS} days, "
                      f"{config.MIN_GAP_DAYS - days} day(s) remaining).")
                return

        req_id = ask_optional_int("  Link to open request id (Enter to skip): ")
        if req_id is not None:
            cur.execute("SELECT * FROM requests WHERE request_id=%s FOR UPDATE", (req_id,))
            req = cur.fetchone()
            if not req or req["status"] != "OPEN":
                print("  That request does not exist or is not OPEN. Nothing saved.")
                conn.rollback()
                return
            if donor["blood_group"] not in config.COMPATIBLE[req["blood_group"]]:
                print(f"  {donor['blood_group']} is not compatible with "
                      f"{req['blood_group']}. Nothing saved.")
                conn.rollback()
                return

        cur.execute("UPDATE donors SET last_donation_date=%s, available='NO' "
                    "WHERE donor_code=%s", (date.today(), code))
        if req_id is not None:
            received = req["units_received"] + 1
            status = "FULFILLED" if received >= req["units_needed"] else "OPEN"
            cur.execute("UPDATE requests SET units_received=%s, status=%s "
                        "WHERE request_id=%s", (received, status, req_id))
        conn.commit()
        print(f"  [SUCCESS] Donation recorded for {code}. Donor is now marked unavailable.")
        if req_id is not None:
            print(f"  Request #{req_id}: {received}/{req['units_needed']} unit(s) -> {status}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
