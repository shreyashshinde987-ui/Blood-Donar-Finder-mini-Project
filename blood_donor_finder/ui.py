"""Small console display helpers."""
from tabulate import tabulate


def banner(title):
    print("\n" + "=" * 54)
    print(f"  {title}")
    print("=" * 54)


def print_table(df, raw=False):
    """raw=True shows values exactly as text (no number reformatting)."""
    if df is None or len(df) == 0:
        print("  No records found.")
        return
    print(tabulate(df, headers="keys", tablefmt="grid",
                   showindex=False, missingval="-", floatfmt=".2f",
                   disable_numparse=raw))
