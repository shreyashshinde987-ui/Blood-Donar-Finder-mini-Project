# Emergency Blood Donor Finder

Console-based mini project: Python, MySQL, Pandas, NumPy, Matplotlib.
Finds compatible, available and eligible blood donors for an emergency request.
All data is **synthetic** (dummy donor codes and dummy phone numbers).
Educational project - not a medical eligibility checker.

## Folder structure

```
blood_donor_finder/
├── venv/               (you create this)
├── .env                database settings (not committed to Git)
├── .env.example        copy of .env with placeholder values
├── .gitignore          .env, venv, __pycache__/
├── requirements.txt
├── config.py           reads .env, project rules, blood-group compatibility table
├── login.py            administrator login (salted + hashed password)
├── main.py             starts the app, shows the menu
├── db.py               MySQL connection helpers
├── ui.py               table/banner display (tabulate)
├── validators.py       input checking
├── donors.py           register, update, search, list donors
├── matching.py         emergency compatibility search + ranking
├── requests_log.py     emergency requests + donation recording
├── reports.py          Pandas / NumPy reports
├── charts.py           Matplotlib charts (PNG) + CSV export
├── schema.sql          database tables
├── sample_data.sql     36 synthetic donors + 4 requests
├── setup_db.py         one-time database setup
└── reports/            charts and CSV files are saved here
```

## How to run

1. Install Python 3.8+ and MySQL. Make sure MySQL is running.
2. Open the folder in VS Code, then in the terminal:

```
python -m venv venv
venv\Scripts\activate            (Windows)       source venv/bin/activate   (Linux/Mac)
pip install -r requirements.txt
```

3. Open `.env` and put your MySQL password in `DB_PASSWORD`.
4. Create the database, tables and sample data (one time):

```
python setup_db.py
```

   (Use `python setup_db.py --no-sample` for tables only. You can also run
   `schema.sql` and `sample_data.sql` in MySQL Workbench instead.)

5. Start the program:

```
python main.py
```

On the very first run it asks you to create the administrator username and password.

## Menu

| # | Option | What it does |
|---|--------|--------------|
| 1 | Register Donor | Adds a donor with validation (age, blood group, 10-digit number, consent) |
| 2 | Update Donor | Toggle availability, change contact, city or consent |
| 3 | Search Donors | By blood group and city (available + consented only) |
| 4 | EMERGENCY Search | Compatible donors, exact group first, longest-waiting donor first |
| 5 | Record a Donation | Enforces the minimum gap, updates the donor, can link to an open request |
| 6 | Log Emergency Request | Stores a request (OPEN / FULFILLED / CANCELLED) |
| 7 | View / Cancel Requests | Lists requests by status, cancels open ones |
| 8 | Reports | 7 Pandas/NumPy reports incl. shortage analysis |
| 9 | Charts | 4 PNG charts saved in `reports/` |
| 10 | Export CSV | Saves 4 CSV files in `reports/` |
| 11 | View All Donors | Full donor table |

## Rules (change in `.env` / `config.py`)

* A donor is **eligible** only if: available = YES, consent = YES, and never donated
  or last donated at least `MIN_GAP_DAYS` (default 90) days ago. This is your documented
  project assumption, not medical advice.
* Age must be 18-65.
* Compatibility table (recipient -> donor groups) is in `config.py` (`COMPATIBLE`).
* After a donation is recorded the donor is set to unavailable; use option 2 to mark the
  donor available again later.

## Test cases to show in the viva

| ID | Scenario | Expected result |
|----|----------|-----------------|
| T1 | Blood group "C+" | Rejected, asks again |
| T2 | Duplicate donor code (e.g. DON001) | "Already exists", nothing saved |
| T3 | Age 17 or 66 | Rejected |
| T4 | Emergency search for O- | Only O- donors listed |
| T5 | Emergency search for AB- | Compatible groups listed (A-, B-, AB-, O-), exact AB- first |
| T6 | Donor who donated 30-60 days ago | Not in the emergency list |
| T7 | Donor with no consent / unavailable | Not in the emergency list |
| T8 | City with no eligible donors | "Search all cities instead?" offered |
| T9 | Record donation for DON020 (89 days ago with sample data) | Refused, 1 day remaining |
| T10 | Donation linked to a request with an incompatible group | Refused, nothing saved |
| T11 | Wrong login 3 times | Program exits |
| T12 | Wrong DB password in `.env` | Friendly error message, no crash |

(Sample-data dates are relative to today, so T6/T9 work on any day.)

## Viva talking points

* **Compatibility matching** (`COMPATIBLE` dictionary) - why exact-only search misses donors.
* **Eligibility rule** - availability + consent + donation gap, in SQL and in Pandas (`np.where`, `np.select`).
* **Ranking** - exact match first, then longest time since last donation (never-donated first).
* **Transactions** - `record_donation` updates the donor and the request together, or neither.
* **Security** - password stored as PBKDF2 hash with salt; database password kept in `.env`.
* **Shortage analysis** - open demand vs eligible compatible donors per group.

## Limitations / future work

Single administrator, console only, synthetic data, no SMS/GPS. Future: SMS alerts,
distance-based search, multiple roles.
