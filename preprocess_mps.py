#!/usr/bin/env python3
"""
Pre-process Lok Sabha / Rajya Sabha CSV files into normalized outputs.

Inputs (auto-detected first available):
  - raw_loksabha.csv OR 18th_Lok_Sabha_MPs_Geocoded.xlsx - Sheet1.csv
  - raw_rajyasabha.csv OR India MPs Database - Rajya Sabha (2024).csv

Outputs:
  - loksabha.csv
  - rajyasabha.csv

Rules:
  - Normalize to required columns:
    Member ID, Name, Party, Constituency, State, Email, Phone Local,
    Education, Age, Latitude, Longitude, Sansad URL
  - Strip all non-digits from phone, and prefix with '91' when 10 digits
  - Drop rows missing Name or Constituency
"""

import csv
import re
from pathlib import Path


TARGET_COLUMNS = [
    "Member ID",
    "Name",
    "Party",
    "Constituency",
    "State",
    "Email",
    "Phone Local",
    "Education",
    "Age",
    "Latitude",
    "Longitude",
    "Sansad URL",
]


ALIASES = {
    "Member ID": [
        "Member ID",
        "member id",
        "member_id",
        "id",
        "mp id",
        "mp_id",
    ],
    "Name": ["Name", "name", "member name", "mp name", "full name"],
    "Party": ["Party", "party", "political party"],
    "Constituency": ["Constituency", "constituency", "seat", "district"],
    "State": ["State", "state", "state/ut", "state ut", "province"],
    "Email": ["Email", "email", "email_0", "email_1", "e-mail", "mail"],
    "Phone Local": [
        "Phone Local",
        "phone local",
        "phone",
        "mobile",
        "contact",
        "Phone Permanent_0",
        "Phone Permanent",
    ],
    "Education": ["Education", "education", "qualification", "academic"],
    "Age": ["Age", "age"],
    "Latitude": ["Latitude", "latitude", "lat"],
    "Longitude": ["Longitude", "longitude", "lng", "lon"],
    "Sansad URL": ["Sansad URL", "sansad url", "url", "profile url", "link"],
}


def norm_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (value or "").strip().lower())


def build_header_map(headers):
    normalized = {norm_key(h): h for h in headers}
    mapping = {}
    for target, aliases in ALIASES.items():
        found = None
        for alias in aliases:
            k = norm_key(alias)
            if k in normalized:
                found = normalized[k]
                break
        mapping[target] = found
    return mapping


def sanitize_phone(phone_value: str) -> str:
    digits = re.sub(r"\D+", "", phone_value or "")
    if len(digits) == 10:
        return "91" + digits
    return digits


def pick(row, key_name, header_map):
    src = header_map.get(key_name)
    if not src:
        return ""
    return (row.get(src) or "").strip()


def choose_input(root: Path, candidates):
    for name in candidates:
        p = root / name
        if p.exists():
            return p
    return None


def process_file(input_path: Path, output_path: Path, house: str):
    if not input_path or not input_path.exists():
        print(f"[WARN] Input not found: {input_path}")
        return

    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        header_map = build_header_map(headers)

        cleaned_rows = []
        for row in reader:
            out = {col: pick(row, col, header_map) for col in TARGET_COLUMNS}
            out["Phone Local"] = sanitize_phone(out["Phone Local"])

            # Rajya Sabha source may not have constituency values.
            # Fill with state-level constituency label so rows survive validation.
            if house == "rajyasabha" and not out["Constituency"] and out["State"]:
                out["Constituency"] = f"{out['State']} (Rajya Sabha)"

            # Validation rule: drop rows missing Name or Constituency
            if not out["Name"] or not out["Constituency"]:
                continue

            cleaned_rows.append(out)

    with output_path.open("w", encoding="utf-8", newline="") as out_f:
        writer = csv.DictWriter(out_f, fieldnames=TARGET_COLUMNS)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    print(f"[OK] Wrote {len(cleaned_rows)} rows -> {output_path}")


def main():
    root = Path(".")
    lok_input = choose_input(
        root,
        ["raw_loksabha.csv", "18th_Lok_Sabha_MPs_Geocoded.xlsx - Sheet1.csv"],
    )
    raj_input = choose_input(
        root,
        ["raw_rajyasabha.csv", "India MPs Database - Rajya Sabha (2024).csv"],
    )

    process_file(lok_input, root / "loksabha.csv", "loksabha")
    process_file(raj_input, root / "rajyasabha.csv", "rajyasabha")


if __name__ == "__main__":
    main()
