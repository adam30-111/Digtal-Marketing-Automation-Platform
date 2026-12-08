"""
Process marketing campaign data.

Reads  : campaigns_data.csv
Writes : campaigns_kpis.csv

Expected columns:
    campaign_name, channel, date, impressions, clicks, leads, conversions, spend
"""

import re
import warnings

import pandas as pd

INPUT_FILE = r"D:\Depi Project\campaigns_data.csv"
OUTPUT_FILE = r"D:\Depi Project\campaigns_kpis.csv"

COUNT_COLUMNS = ["impressions", "clicks", "leads", "conversions"]
MONEY_COLUMNS = ["spend"]

# For numeric dates where both parts could be a month (e.g. 03/04/2021), which
# comes first? True -> day/month/year (3 April), False -> month/day/year (March 4).
# Unambiguous dates such as 25/12/2021 or 12/25/2021 are detected automatically.
AMBIGUOUS_DAY_FIRST = True

# ----------------------------------------------------------------------
# Date-cleaning helpers
# ----------------------------------------------------------------------
# Values that should be treated as "no date"
_PLACEHOLDERS = {"", "nan", "nat", "none", "null", "n/a", "na"}

# Trailing time part, e.g. " 10:30", "T10:30:00Z", " 5:30 PM", "T08:00:00-05:00"
_TIME_PART = re.compile(
    r"[T\s]+\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?\s*(?:[AaPp][Mm])?\s*(?:Z|[+-]\d{2}:?\d{2})?\s*$"
)

# Any run of spaces, slashes, dots, commas, underscores or dashes
_SEPARATORS = re.compile(r"[\s/\\.,_\-]+")

# Patterns that are checked after separators are normalised to "-"
_YEAR_FIRST = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")      # 2020-5-20
_YEAR_FIRST_COMPACT = re.compile(r"^(\d{4})(\d{2})(\d{2})$")    # 20200520
_YEAR_LAST = re.compile(r"^(\d{1,2})-(\d{1,2})-(\d{4})$")       # 20-5-2020 / 5-20-2020


def _build_date(year, month, day):
    """Return a Timestamp, or NaT if the combination isn't a real date (e.g. Feb 30)."""
    try:
        return pd.Timestamp(year=int(year), month=int(month), day=int(day))
    except (ValueError, OverflowError):
        return pd.NaT


def _parse_one_date(value, day_first: bool):
    """Parse a single messy date value into a Timestamp (or NaT)."""
    if pd.isna(value):
        return pd.NaT

    text = str(value).strip()
    if text.lower() in _PLACEHOLDERS:
        return pd.NaT

    # 1) Drop any time-of-day part, then normalise every separator to "-"
    text = _TIME_PART.sub("", text)
    text = _SEPARATORS.sub("-", text).strip("-")

    # 2) Year first: 2020-5-20 (also "2020 5 20", "2020/05/20", "2020.5.20")
    match = _YEAR_FIRST.match(text) or _YEAR_FIRST_COMPACT.match(text)
    if match:
        year, month, day = match.groups()
        return _build_date(year, month, day)

    # 3) Year last: 20-5-2020 or 5-20-2020
    match = _YEAR_LAST.match(text)
    if match:
        a, b, year = int(match.group(1)), int(match.group(2)), match.group(3)
        if a > 12:        # first part can only be a day
            day, month = a, b
        elif b > 12:      # second part can only be a day
            month, day = a, b
        elif day_first:   # ambiguous -> use the configured convention
            day, month = a, b
        else:
            month, day = a, b
        return _build_date(year, month, day)

    # 4) Month names ("May 20, 2020", "20 May 2020"). Only attempted when the
    #    text has a letter AND a 4-digit year, so junk like "12" or "may" can't
    #    be silently turned into a made-up date.
    if re.search(r"[A-Za-z]", text) and re.search(r"\d{4}", text):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return pd.to_datetime(text, dayfirst=day_first, errors="coerce")

    return pd.NaT


def clean_dates(series: pd.Series, day_first: bool = AMBIGUOUS_DAY_FIRST) -> pd.Series:
    """
    Convert messy date values to datetime64 without dropping valid dates.

    Handles, for example:
        "2020 5 20", "2025-12-30", "2021/7/4", " 2022 . 1 . 9 ", "20230115",
        "25/12/2021", "12/25/2021", "May 20, 2020", "20 May 2020",
        "2020-05-20 10:30:00", "2020-05-20T10:30:00Z"

    Genuinely invalid or missing values (e.g. "not a date", "2021-02-30", blank)
    become NaT, so the rest of the pipeline keeps working.
    """
    parsed = series.map(lambda value: _parse_one_date(value, day_first))
    return pd.to_datetime(parsed, errors="coerce")


# ----------------------------------------------------------------------
# Numeric / KPI helpers
# ----------------------------------------------------------------------
def clean_numeric(series: pd.Series) -> pd.Series:
    """
    Convert a column to numbers.

    Strips currency symbols, commas and spaces (e.g. "$1,250.50" -> 1250.50).
    Anything that still can't be parsed becomes NaN.
    """
    cleaned = series.astype("string").str.replace(r"[^\d.\-]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def safe_ratio(numerator: pd.Series, denominator: pd.Series, multiplier: float = 1.0) -> pd.Series:
    """
    Compute (numerator / denominator) * multiplier, rounded to 2 decimals.

    If the denominator is 0, the result is NaN (not inf, no exception),
    because a rate/cost can't be meaningfully calculated in that case.
    """
    safe_denominator = denominator.where(denominator != 0)  # 0 -> NaN
    return ((numerator / safe_denominator) * multiplier).round(2)


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Load data
    # ------------------------------------------------------------------
    df = pd.read_csv(INPUT_FILE, dtype=str)  # read all as text; we clean explicitly

    # Tidy text columns (remove leading/trailing whitespace)
    for col in ["campaign_name", "channel"]:
        df[col] = df[col].str.strip()

    # ------------------------------------------------------------------
    # 2. Clean data
    # ------------------------------------------------------------------
    # Dates -> datetime, then format consistently as YYYY-MM-DD
    df["date"] = clean_dates(df["date"])
    invalid_dates = df["date"].isna().sum()
    if invalid_dates:
        print(f"Warning: {invalid_dates} row(s) have an unreadable date (left blank).\n")
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # Numeric columns -> numbers; missing/invalid values filled with 0
    for col in COUNT_COLUMNS:
        df[col] = clean_numeric(df[col]).fillna(0).round().astype(int)
    for col in MONEY_COLUMNS:
        df[col] = clean_numeric(df[col]).fillna(0.0).astype(float)

    # ------------------------------------------------------------------
    # 3. KPIs (division-by-zero safe)
    # ------------------------------------------------------------------
    df["ctr"] = safe_ratio(df["clicks"], df["impressions"], multiplier=100)
    df["conversion_rate"] = safe_ratio(df["conversions"], df["clicks"], multiplier=100)
    df["cpl"] = safe_ratio(df["spend"], df["leads"])

    # ------------------------------------------------------------------
    # 4. Output
    # ------------------------------------------------------------------
    print(df.to_string(index=False, na_rep="N/A"))

    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved cleaned data with KPIs to '{OUTPUT_FILE}'.")


if __name__ == "__main__":
    main()
