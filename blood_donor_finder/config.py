"""Settings for the Emergency Blood Donor Finder.
Secrets (DB password etc.) are read from the .env file, never written in code."""
import os
from dotenv import load_dotenv

load_dotenv()

# ---- Database settings (from .env) ----
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "blood_donor_db")

# ---- Project rules (documented assumptions, not medical advice) ----
MIN_GAP_DAYS = int(os.getenv("MIN_GAP_DAYS", "90"))   # days between two donations
MIN_AGE, MAX_AGE = 18, 65
MAX_LOGIN_ATTEMPTS = 3
MIN_PASSWORD_LEN = 6
REPORT_DIR = "reports"

BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")

# recipient group -> donor groups that are compatible (red blood cells, ABO/Rh)
COMPATIBLE = {
    "A+":  ["A+", "A-", "O+", "O-"],
    "A-":  ["A-", "O-"],
    "B+":  ["B+", "B-", "O+", "O-"],
    "B-":  ["B-", "O-"],
    "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
    "AB-": ["A-", "B-", "AB-", "O-"],
    "O+":  ["O+", "O-"],
    "O-":  ["O-"],
}
