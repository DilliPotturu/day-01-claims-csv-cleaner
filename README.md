# Day 1 — Healthcare Claims CSV Cleaner

## What this solves

In healthcare data engineering, raw claims files arrive from hospitals, clinics, and providers every day — and they are always dirty. A single bad record flowing downstream can cause wrong reimbursements, compliance failures, or incorrect quality scores (HEDIS/STARS).

This script automatically profiles, validates, and cleans a Medicare claims CSV file — detecting 10 common data quality issues and splitting records into a clean file (ready for downstream processing) and a flagged file (sent to the business team for investigation).

This is the first thing a data engineer builds before any pipeline goes to production.

---

## 10 issues detected and handled

| # | Issue | Example | Action |
|---|-------|---------|--------|
| 1 | Duplicate claim_id | CLM001 appears twice | Remove — keep first |
| 2 | Inconsistent claim_status case | `paid` vs `PAID` | Fix — uppercase all |
| 3 | Wrong date format | `2024/03/10` vs `2024-01-15` | Fix — standardize to datetime |
| 4 | Impossible service date | Month 13 — `2024-13-01` | Flag — converted to NaT |
| 5 | Discharge before service date | Discharged Jun 20, admitted Jun 22 | Flag — logical impossibility |
| 6 | Negative claim amount | `-$150.00` | Flag — invalid in claims |
| 7 | Missing member_id | CLM004 has no member | Flag — cannot process |
| 8 | Invalid NPI — all zeros | `000000000` | Flag — not a real provider |
| 9 | Missing NPI | CLM009 has no provider | Flag — cannot process |
| 10 | Minor patient | DOB 2010 — under 18 in 2024 | Flag — requires review |

---

## How to run

```bash
# Clone the repo
git clone https://github.com/DilliPotturu/day-01-claims-csv-cleaner.git
cd day-01-claims-csv-cleaner

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the cleaner
python cleaner.py

**Output:**
- `claims_clean.csv` — records that passed all validations, ready for downstream loading
- `claims_flagged.csv` — records with issues, routed to business team for review

---

## Sample output

====================================================
  CLAIMS DATA QUALITY REPORT
====================================================
  Total records loaded:          12
  Duplicates removed:            1
  Records processed:             11

  Issues detected:
    Invalid service date:        1
    Discharge before service:    1
    Negative claim amount:       1
    Missing member_id:           1
    Invalid NPI:                 2
    Missing diagnosis code:      1
    Missing claim amount:        1
    Minor patients:              1

  Clean  → claims_clean.csv:    2 records
  Flagged → claims_flagged.csv: 9 records
====================================================

---

## Key concepts demonstrated

**Quarantine pattern** — Instead of dropping bad records, the pipeline splits them into clean vs flagged. Clean records flow to Snowflake. Flagged records go to the claims operations team for manual review and resubmission. Nothing is silently deleted.

**NaN float bug** — When a numeric column has even one null, pandas loads it as `float64`. So `1234567890` becomes `1234567890.0` — breaking string length checks on NPI. Always strip `.0` before validating numeric identifiers.

**Flag vs fix** — Format issues (date separators, case) are safe to fix programmatically. Business logic issues (negative amounts, impossible dates, missing IDs) are flagged for human review — an engineer never makes the business decision.

---

## What I learned

- `df.isnull().sum()` is always the first move on any new dataset — it tells you the scope of the problem before you write a single fix
- Pandas loads numeric columns with nulls as `float64` — IDs silently get `.0` appended, breaking all string-length validations
- The quarantine pattern (clean vs flagged split) is standard in every production healthcare pipeline
- Never drop records in healthcare data — claims represent money and compliance obligations

---

## Tech used

- Python 3.11
- pandas
- Real-world healthcare data patterns (Medicare claims format, NPI validation, HIPAA-adjacent fields)

---

## Part of #100DaysOfPython

Building one Python project every day — each solving a real data engineering problem.
Follow along: [github.com/DilliPotturu](https://github.com/DilliPotturu)

*Day 1 of 100*
