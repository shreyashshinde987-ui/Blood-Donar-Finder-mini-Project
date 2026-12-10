"""Pandas / NumPy reports."""
import numpy as np
import pandas as pd

import config
from db import query_df
from ui import banner, print_table
from validators import ask_int


def load_donors():
    df = query_df("SELECT donor_id, donor_code, age, city, blood_group, "
                  "last_donation_date, available, consent_given FROM donors")
    if df.empty:
        return df
    df["last_donation_date"] = pd.to_datetime(df["last_donation_date"])
    today = pd.Timestamp.today().normalize()
    df["days_since_last"] = (today - df["last_donation_date"]).dt.days
    gap_ok = df["days_since_last"].isna() | (df["days_since_last"] >= config.MIN_GAP_DAYS)
    df["eligible"] = np.where(
        (df["available"] == "YES") & (df["consent_given"] == "YES") & gap_ok, True, False)
    df["reason"] = np.select(
        [df["consent_given"] != "YES", df["available"] != "YES", ~gap_ok],
        ["No consent", "Marked unavailable", "Donated recently"],
        default="Eligible")
    return df


def load_requests():
    return query_df("SELECT request_id, request_date, patient_code, blood_group, city, "
                    "units_needed, units_received, status FROM requests")


def donors_per_group(df):
    out = pd.DataFrame({"blood_group": list(config.BLOOD_GROUPS)})
    out["total_donors"] = out["blood_group"].map(df["blood_group"].value_counts()).fillna(0).astype(int)
    out["eligible_now"] = out["blood_group"].map(
        df[df["eligible"]]["blood_group"].value_counts()).fillna(0).astype(int)
    return out


def availability_summary(df):
    total = len(df)
    rows = []
    for label, mask in [("Available", df["available"] == "YES"),
                        ("Unavailable", df["available"] == "NO"),
                        ("Consent given", df["consent_given"] == "YES"),
                        ("Eligible now", df["eligible"])]:
        n = int(mask.sum())
        rows.append([label, n, round(n / total * 100, 1)])
    return pd.DataFrame(rows, columns=["category", "donors", "percent"])


def city_summary(df):
    g = df.groupby("city").agg(total_donors=("donor_id", "count"),
                               eligible_now=("eligible", "sum")).reset_index()
    g["eligible_now"] = g["eligible_now"].astype(int)
    return g.sort_values("total_donors", ascending=False)


def eligibility_summary(df):
    out = df["reason"].value_counts().rename_axis("status").reset_index(name="donors")
    return out


def request_summary(req):
    if req.empty:
        return req
    g = req.groupby("status").agg(requests=("request_id", "count"),
                                  units_needed=("units_needed", "sum"),
                                  units_received=("units_received", "sum")).reset_index()
    return g


def shortage_analysis(df, req):
    """Open demand per blood group vs eligible compatible donors.
    Note: one donor can be compatible with several groups, so this is a quick indicator."""
    open_req = req[req["status"] == "OPEN"] if not req.empty else req
    rows = []
    for group in config.BLOOD_GROUPS:
        if open_req.empty:
            demand = 0
        else:
            sub = open_req[open_req["blood_group"] == group]
            demand = int((sub["units_needed"] - sub["units_received"]).sum())
        supply = int(df[df["eligible"] & df["blood_group"].isin(config.COMPATIBLE[group])].shape[0])
        rows.append([group, demand, supply, max(demand - supply, 0)])
    return pd.DataFrame(rows, columns=["blood_group", "open_units_needed",
                                       "eligible_compatible_donors", "shortage"])


def donation_gap_stats(df):
    days = df["days_since_last"].dropna().to_numpy(dtype=float)
    if days.size == 0:
        return None
    return pd.DataFrame({
        "statistic": ["Donors who have donated", "Mean days since last donation",
                      "Median days", "25th percentile", "75th percentile"],
        "value": [str(days.size), f"{np.mean(days):.1f}", f"{np.median(days):.1f}",
                  f"{np.percentile(days, 25):.1f}", f"{np.percentile(days, 75):.1f}"]})


def reports_menu():
    df = load_donors()
    if df.empty:
        print("\n  No donor data yet. Register donors first.")
        return
    req = load_requests()
    banner("REPORTS")
    print("  1. Donors per blood group     5. Request status summary")
    print("  2. Availability summary       6. Shortage analysis")
    print("  3. City-wise donors           7. Days since last donation (NumPy)")
    print("  4. Eligibility breakdown")
    choice = ask_int("  Choose (1-7): ", 1, 7)
    print()
    if choice == 1:
        print_table(donors_per_group(df))
    elif choice == 2:
        print_table(availability_summary(df))
    elif choice == 3:
        print_table(city_summary(df))
    elif choice == 4:
        print_table(eligibility_summary(df))
    elif choice == 5:
        print_table(request_summary(req))
    elif choice == 6:
        print_table(shortage_analysis(df, req))
        print("\n  shortage > 0 means open demand is higher than eligible compatible donors.")
    else:
        print_table(donation_gap_stats(df), raw=True)
