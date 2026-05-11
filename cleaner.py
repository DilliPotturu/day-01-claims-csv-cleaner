import pandas as pd

# ── LOAD ──────────────────────────────────────────────────────────────────────
df = pd.read_csv("claims_data.csv")

print(f"Rows loaded: {len(df)}")
print(f"Columns: {list(df.columns)}")
print(f"\nNull counts per column:")
print(df.isnull().sum())

# ── FIX 1: Standardize claim_status to uppercase ──────────────────────────────
print("\n--- FIX 1: claim_status ---")
print("Before:", df["claim_status"].value_counts().to_dict())
df["claim_status"] = df["claim_status"].str.upper()
print("After: ", df["claim_status"].value_counts().to_dict())

# ── FIX 2: Remove duplicate claim_ids ─────────────────────────────────────────
print("\n--- FIX 2: Duplicates ---")
dupes = df.duplicated(subset="claim_id").sum()
print(f"Duplicates found: {dupes}")
df = df.drop_duplicates(subset="claim_id", keep="first")
print(f"Rows after dedup: {len(df)}")

# ── FIX 3: Standardize service_date format ────────────────────────────────────
print("\n--- FIX 3: service_date format ---")
print("Before:", df["service_date"].unique())
df["service_date"] = pd.to_datetime(df["service_date"], format="mixed", errors="coerce")
print("After: ", df["service_date"].unique())

# ── FIX 4: Standardize discharge_date format ──────────────────────────────────
df["discharge_date"] = pd.to_datetime(df["discharge_date"], format="mixed", errors="coerce")
print("\ndischarge_date converted")

# ── FIX 5: Flag invalid service_date (impossible dates → NaT) ─────────────────
print("\n--- FIX 5: Invalid service dates ---")
invalid_dates = df[df["service_date"].isna()]
print(f"Records with invalid service_date: {len(invalid_dates)}")
print(invalid_dates[["claim_id", "service_date"]])

# ── FIX 6: Flag discharge before service date ─────────────────────────────────
print("\n--- FIX 6: Discharge before service date ---")
bad_dates = df[
    df["discharge_date"].notna() &
    (df["discharge_date"] < df["service_date"])
]
print(f"Records where discharge < service: {len(bad_dates)}")
print(bad_dates[["claim_id", "service_date", "discharge_date"]])

# ── FIX 7: Flag negative claim amounts ────────────────────────────────────────
print("\n--- FIX 7: Negative claim amounts ---")
negative = df[df["claim_amount"] < 0]
print(f"Records with negative amount: {len(negative)}")
print(negative[["claim_id", "claim_amount"]])

# ── FIX 8: Flag missing member_id ─────────────────────────────────────────────
print("\n--- FIX 8: Missing member_id ---")
missing_member = df[df["member_id"].isna()]
print(f"Records with no member_id: {len(missing_member)}")
print(missing_member[["claim_id", "member_id"]])

# ── FIX 9: Flag invalid NPI ───────────────────────────────────────────────────
print("\n--- FIX 9: Invalid NPI ---")
# NPI loaded as float due to nulls — strip the .0 before string checks
df["provider_npi"] = df["provider_npi"].astype(str).str.replace(".0", "", regex=False).str.strip()
invalid_npi = df[
    (df["provider_npi"] == "nan") |         # was null
    (df["provider_npi"] == "000000000") |   # all zeros
    (df["provider_npi"].str.len() != 10)    # wrong length
]
print(f"Records with invalid NPI: {len(invalid_npi)}")
print(invalid_npi[["claim_id", "provider_npi"]])

# ── FIX 10: Flag minor patients ───────────────────────────────────────────────
print("\n--- FIX 10: Minor patients ---")
df["member_dob"] = pd.to_datetime(df["member_dob"], errors="coerce")
minors = df[df["member_dob"].dt.year > 2006]
print(f"Records with minor patients: {len(minors)}")
print(minors[["claim_id", "member_dob"]])

# ── SPLIT: Clean vs Flagged ───────────────────────────────────────────────────
clean = df[
    df["service_date"].notna() &
    df["member_id"].notna() &
    df["diagnosis_code"].notna() &
    (df["claim_amount"].fillna(0) > 0) &
    ~df["claim_id"].isin(bad_dates["claim_id"]) &
    ~df["claim_id"].isin(invalid_npi["claim_id"]) &
    ~df["claim_id"].isin(minors["claim_id"])
]

flagged = df[~df.index.isin(clean.index)]

# ── SAVE ──────────────────────────────────────────────────────────────────────
clean.to_csv("claims_clean.csv", index=False)
flagged.to_csv("claims_flagged.csv", index=False)

# ── QUALITY REPORT ────────────────────────────────────────────────────────────
print("\n" + "=" * 52)
print("  CLAIMS DATA QUALITY REPORT")
print("=" * 52)
print(f"  Total records loaded:          12")
print(f"  Duplicates removed:            {dupes}")
print(f"  Records processed:             {len(df)}")
print(f"")
print(f"  Issues detected:")
print(f"    Invalid service date:        {df['service_date'].isna().sum()}")
print(f"    Discharge before service:    {len(bad_dates)}")
print(f"    Negative claim amount:       {len(negative)}")
print(f"    Missing member_id:           {df['member_id'].isna().sum()}")
print(f"    Invalid NPI:                 {len(invalid_npi)}")
print(f"    Missing diagnosis code:      {df['diagnosis_code'].isna().sum()}")
print(f"    Missing claim amount:        {df['claim_amount'].isna().sum()}")
print(f"    Minor patients:              {len(minors)}")
print(f"")
print(f"  Clean  → claims_clean.csv:    {len(clean)} records")
print(f"  Flagged → claims_flagged.csv: {len(flagged)} records")
print("=" * 52)
