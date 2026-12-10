"""Emergency Blood Donor Finder - console application entry point."""
import sys
import mysql.connector

import config
import db
from login import login
from ui import banner
from validators import ask_int
import donors
import matching
import requests_log
import reports
import charts

MENU = """
 1. Register Donor
 2. Update Donor (availability / contact / city / consent)
 3. Search Donors (blood group + city)
 4. EMERGENCY Search (compatible donors)
 5. Record a Donation
 6. Log Emergency Request
 7. View / Cancel Requests
 8. Reports
 9. Charts (saved as PNG)
10. Export CSV
11. View All Donors
 0. Exit"""


def requests_menu():
    print("  1. View requests   2. Cancel a request")
    if ask_int("  Choose (1-2): ", 1, 2) == 1:
        requests_log.view_requests()
    else:
        requests_log.cancel_request()


ACTIONS = {
    1: donors.register_donor,
    2: donors.update_donor,
    3: donors.search_donors,
    4: matching.emergency_search,
    5: requests_log.record_donation,
    6: requests_log.log_request_menu,
    7: requests_menu,
    8: reports.reports_menu,
    9: charts.make_all_charts,
    10: charts.export_csv,
    11: donors.list_all_donors,
}


def main():
    ok, reason = db.check_connection()
    if not ok:
        print("Cannot connect to MySQL:", reason)
        print("Check the values in your .env file and that MySQL is running.")
        print("If the database does not exist yet, run:  python setup_db.py")
        sys.exit(1)

    user = login()
    if not user:
        sys.exit(1)

    while True:
        banner(f"EMERGENCY BLOOD DONOR FINDER   (user: {user})")
        print(MENU)
        try:
            choice = ask_int("\nEnter your choice (0-11): ", 0, 11)
            if choice == 0:
                print("Goodbye.")
                break
            ACTIONS[choice]()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        except mysql.connector.Error as e:
            print(f"\n[DATABASE ERROR] {e}")
        except Exception as e:          # keep the program alive for the demo
            print(f"\n[ERROR] Something went wrong: {e}")


if __name__ == "__main__":
    main()
