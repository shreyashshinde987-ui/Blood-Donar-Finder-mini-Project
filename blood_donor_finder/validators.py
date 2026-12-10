"""Input helpers: every function keeps asking until the input is valid."""
import re
from datetime import datetime, date
from config import BLOOD_GROUPS


def ask_text(prompt, allow_blank=False):
    while True:
        value = input(prompt).strip()
        if value or allow_blank:
            return value
        print("  Input cannot be empty.")


def ask_int(prompt, lo=None, hi=None):
    while True:
        try:
            n = int(input(prompt).strip())
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if lo is not None and n < lo:
            print(f"  Value must be at least {lo}.")
            continue
        if hi is not None and n > hi:
            print(f"  Value must be at most {hi}.")
            continue
        return n


def ask_optional_int(prompt):
    """Whole number, or None if the user just presses Enter."""
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return None
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
        print("  Please enter a positive whole number or press Enter to skip.")


def ask_blood_group(prompt="Blood group (A+, A-, B+, B-, AB+, AB-, O+, O-): "):
    while True:
        value = input(prompt).strip().upper()
        if value in BLOOD_GROUPS:
            return value
        print("  Invalid blood group. Choose one of:", ", ".join(BLOOD_GROUPS))


def ask_phone(prompt="Contact number (10 digits, dummy number): "):
    while True:
        value = input(prompt).strip()
        if re.fullmatch(r"\d{10}", value):
            return value
        print("  Contact number must be exactly 10 digits.")


def ask_yes_no(prompt):
    while True:
        value = input(prompt + " (y/n): ").strip().lower()
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False
        print("  Please type y or n.")


def ask_date(prompt, allow_blank=False):
    """Date as YYYY-MM-DD that is not in the future. Blank -> None if allowed."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and allow_blank:
            return None
        try:
            d = datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            print("  Use the format YYYY-MM-DD (example 2026-11-15).")
            continue
        if d > date.today():
            print("  Date cannot be in the future.")
            continue
        return d


def ask_city(prompt="City: ", allow_blank=False):
    value = ask_text(prompt, allow_blank)
    return value.title()
