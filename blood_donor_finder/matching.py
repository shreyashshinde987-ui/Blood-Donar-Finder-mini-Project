"""Emergency search: compatible + available + consented + eligible donors, ranked."""
import pandas as pd

import config
from db import query_df
from ui import banner, print_table
from validators import ask_blood_group, ask_city, ask_int, ask_text, ask_yes_no
from requests_log import log_request


def find_compatible_donors(need_group, city=None):
    groups = config.COMPATIBLE[need_group]
    placeholders = ",".join(["%s"] * len(groups))
    sql = (f"SELECT donor_code, blood_group, city, contact_no, last_donation_date, "
           f"DATEDIFF(CURDATE(), last_donation_date) AS days_since_last "
           f"FROM donors WHERE blood_group IN ({placeholders}) "
           f"AND available='YES' AND consent_given='YES' "
           f"AND (last_donation_date IS NULL OR "
           f"last_donation_date <= DATE_SUB(CURDATE(), INTERVAL %s DAY))")
    params = list(groups) + [config.MIN_GAP_DAYS]
    if city:
        sql += " AND city=%s"
        params.append(city)
    df = query_df(sql, params)
    if df.empty:
        return df

    df["exact"] = df["blood_group"] == need_group
    # donors who never donated count as "waiting the longest"
    df["wait_days"] = df["days_since_last"].fillna(10 ** 6)
    df = df.sort_values(["exact", "wait_days"], ascending=[False, False]).reset_index(drop=True)
    df.insert(0, "rank", df.index + 1)
    df["match"] = df["exact"].map({True: "EXACT", False: "COMPATIBLE"})
    df["last_donation"] = df["last_donation_date"].astype("object").where(
        df["last_donation_date"].notna(), "Never")
    return df[["rank", "donor_code", "blood_group", "match", "city",
               "contact_no", "last_donation"]]


def emergency_search():
    banner("EMERGENCY SEARCH")
    need = ask_blood_group("Blood group needed by the patient: ")
    city = ask_city("City (press Enter to search all cities): ", allow_blank=True)
    units = ask_int("Units needed: ", 1, 20)

    df = find_compatible_donors(need, city or None)
    if df.empty and city:
        print(f"\n  No eligible donor found in {city}.")
        if ask_yes_no("  Search all cities instead?"):
            city = ""
            df = find_compatible_donors(need, None)

    print(f"\n  Compatible donor groups for {need}: {', '.join(config.COMPATIBLE[need])}")
    print(f"  Rule: available, consented, last donation at least {config.MIN_GAP_DAYS} days ago.\n")
    print_table(df)
    print(f"\n  {len(df)} eligible donor(s) found for {units} unit(s) needed.")
    if len(df) < units:
        print("  WARNING: fewer eligible donors than units needed.")

    if ask_yes_no("\n  Log this as an emergency request?"):
        patient = ask_text("  Patient code (dummy, e.g. PAT001): ").upper()
        req_id = log_request(patient, need, city or "Any", units)
        print(f"  [SUCCESS] Request #{req_id} logged as OPEN.")
