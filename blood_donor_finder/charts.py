"""Matplotlib charts (saved as PNG) and CSV export."""
import os
import matplotlib
matplotlib.use("Agg")          # save to files, no pop-up windows
import matplotlib.pyplot as plt
import numpy as np

import config
import reports


def _save(name):
    os.makedirs(config.REPORT_DIR, exist_ok=True)
    path = os.path.join(config.REPORT_DIR, name)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def make_all_charts():
    df = reports.load_donors()
    if df.empty:
        print("\n  No donor data to chart.")
        return
    req = reports.load_requests()
    paths = []

    # 1. donors per blood group (total vs eligible)
    g = reports.donors_per_group(df)
    x = np.arange(len(g))
    plt.figure(figsize=(8, 5))
    plt.bar(x - 0.2, g["total_donors"], 0.4, label="Total donors")
    plt.bar(x + 0.2, g["eligible_now"], 0.4, label="Eligible now")
    plt.xticks(x, g["blood_group"])
    plt.xlabel("Blood group"); plt.ylabel("Number of donors")
    plt.title("Donors per Blood Group"); plt.legend()
    paths.append(_save("donors_per_group.png"))

    # 2. eligibility pie
    e = reports.eligibility_summary(df)
    plt.figure(figsize=(6, 6))
    plt.pie(e["donors"], labels=e["status"], autopct="%1.1f%%", startangle=90)
    plt.title("Donor Eligibility Breakdown")
    paths.append(_save("eligibility_pie.png"))

    # 3. city-wise donors
    c = reports.city_summary(df)
    x = np.arange(len(c))
    plt.figure(figsize=(7, 5))
    plt.bar(x - 0.2, c["total_donors"], 0.4, label="Total donors")
    plt.bar(x + 0.2, c["eligible_now"], 0.4, label="Eligible now")
    plt.xticks(x, c["city"])
    plt.xlabel("City"); plt.ylabel("Number of donors")
    plt.title("City-wise Donors"); plt.legend()
    paths.append(_save("city_donors.png"))

    # 4. open demand vs eligible compatible donors
    s = reports.shortage_analysis(df, req)
    x = np.arange(len(s))
    plt.figure(figsize=(8, 5))
    plt.bar(x - 0.2, s["eligible_compatible_donors"], 0.4, label="Eligible compatible donors")
    plt.bar(x + 0.2, s["open_units_needed"], 0.4, label="Open units needed")
    plt.xticks(x, s["blood_group"])
    plt.xlabel("Blood group needed"); plt.ylabel("Count")
    plt.title("Open Demand vs Eligible Compatible Donors"); plt.legend()
    paths.append(_save("demand_vs_supply.png"))

    print("\n  Charts saved:")
    for p in paths:
        print("   -", p)


def export_csv():
    df = reports.load_donors()
    if df.empty:
        print("\n  No data to export.")
        return
    req = reports.load_requests()
    os.makedirs(config.REPORT_DIR, exist_ok=True)
    files = {
        "donors.csv": df.drop(columns=["donor_id"]),
        "requests.csv": req,
        "donors_per_group.csv": reports.donors_per_group(df),
        "shortage_analysis.csv": reports.shortage_analysis(df, req),
    }
    print("\n  CSV files saved:")
    for name, frame in files.items():
        path = os.path.join(config.REPORT_DIR, name)
        frame.to_csv(path, index=False)
        print("   -", path)
