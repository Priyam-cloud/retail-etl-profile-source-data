<div align="center">

# 🔍 Retail ETL — Profile Source Data

### Key-uniqueness & timestamp profiling for a simulated retail ETL pipeline

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-none%20(stdlib%20only)-brightgreen)
![Tests](https://img.shields.io/badge/validation%20cases-8%2F8%20passing-success)
![Data](https://img.shields.io/badge/data-100%25%20synthetic-blue)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

**Data Engineering Internship · Curriculum V2 · Task 01**

[📄 Full Report](docs/PROFILE_REPORT.md) · [✅ Validation Results](output/validation-results.csv) · [🚀 Quick Start](#-quick-start) · [🧪 Tests](#-validation-evidence)

</div>

---

## 📌 Overview

Before building any ETL pipeline, you need to know whether the source data can be trusted. This project profiles a synthetic retail event feed (`practice-data.csv`) and answers two questions:

| ❓ Question | 🎯 Check |
|---|---|
| Can `event_id` and `order_id` be used as unique keys? | Total, blank, unique and duplicate counts |
| Are the `updated_at` timestamps clean and reliable? | Format, nulls, range, ordering, spacing, duplicates |

> ⚠️ **All data in this repository is synthetic practice data.** No credentials, personal information, or real customer records are used.

---

## ✨ Key Findings

<table>
<tr>
<td align="center"><h3>160</h3>records · 6 fields</td>
<td align="center"><h3>160 / 160</h3>unique <code>event_id</code></td>
<td align="center"><h3>160 / 160</h3>unique <code>order_id</code></td>
<td align="center"><h3>0</h3>null or bad timestamps</td>
</tr>
</table>

| Area | Result |
|---|---|
| 🔑 **Key uniqueness** | `event_id` and `order_id`: 0 blanks, 0 duplicates, one-to-one mapping |
| 🕒 **Timestamp format** | All 160 values are valid ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) |
| 📅 **Time range** | `2026-01-01T08:00:00Z` → `2026-01-07T23:00:00Z` (7 distinct days) |
| ↕️ **Ordering** | Sorted ascending, 0 out-of-order rows |
| ⏱️ **Spacing** | Exactly 3,600 s between every consecutive row (hourly, no gaps) |
| 🔁 **Duplicate timestamps** | 0 |

<details>
<summary><b>📊 Supporting profile (region, status, amount)</b></summary>

| Region | Rows | | Status | Rows |
|---|---|---|---|---|
| South | 47 | | pending | 62 |
| East | 41 | | closed | 51 |
| North | 40 | | open | 47 |
| West | 32 | | | |

`amount`: all numeric, min **102**, max **990**. The data dictionary gives **no unit**, so no currency is assumed.

</details>

---

## 🔄 Workflow

```mermaid
flowchart LR
    A[("📥 practice-data.original.csv<br/>(never modified)")] -->|copy| B["📄 practice-data.working.csv"]
    B --> C{{"🐍 profile_source.py"}}
    C --> D["📦 profile-report.json / .csv"]
    D --> E["📝 docs/PROFILE_REPORT.md"]
    F["🧪 tests/*.csv<br/>(synthetic edge cases)"] --> G{{"✅ run_tests.py"}}
    B --> G
    G --> H["📋 validation-results.csv"]
    H --> E
```

---

## 🚀 Quick Start

**Requirements:** Python 3.8+ — nothing to install (standard library only).

```bash
# 1. Clone
git clone https://github.com/<your-username>/retail-etl-profile-source-data.git
cd retail-etl-profile-source-data

# 2. Profile the data
python profile_source.py input/practice-data.working.csv output/profile-report

# 3. Run all validation cases (regenerates tests/ and output/validation-results.csv)
python run_tests.py
```

<details>
<summary><b>🪟 Windows (PowerShell)</b></summary>

```powershell
py profile_source.py input\practice-data.working.csv output\profile-report
py run_tests.py
```

</details>

---

## 🧪 Validation Evidence

Every case records **expected → observed → evidence**. A test is marked *Pass* only when the observed result matches the expectation.

| ID | Type | Scenario | Result |
|---|---|---|---|
| **T01** | ✅ Normal | `practice-data.csv`: 160 rows, unique keys, expected timestamp range | 🟢 Pass |
| **T02a** | 📭 Empty input | Header-only file → no crash, 0 records | 🟢 Pass |
| **T02b** | 📭 Empty input | Zero-byte file → no crash, schema flagged | 🟢 Pass |
| **T03** | 💥 Violation | Duplicate row appended → `EVENT-0001` and `ORDER-0001` each reported twice | 🟢 Pass |
| **T04** | 💥 Violation | 1 null + 1 wrong-format timestamp → both reported, neither "fixed" | 🟢 Pass |
| **T05** | 💥 Violation | Two rows swapped → `sorted_ascending = False` (line 12) | 🟢 Pass |
| **T06** | 🔒 Integrity | Original input unchanged (SHA-256 verified) | 🟢 Pass |
| **T07** | 🔁 Cross-check | Results match the supplied reference profile | 🟢 Pass |

📋 Full table: [`output/validation-results.csv`](output/validation-results.csv) · 🗒️ Logs: [`logs/`](logs/)

---

## 🗂️ Repository Structure

```text
retail-etl-profile-source-data/
├── 📄 README.md
├── 🐍 profile_source.py          # the profiler (read-only, stdlib only)
├── 🐍 run_tests.py               # builds synthetic test inputs & runs 8 cases
├── 📁 input/
│   ├── practice-data.original.csv    # untouched original
│   ├── practice-data.working.csv     # working copy
│   ├── data-dictionary.csv
│   └── SHA256SUMS.txt                # integrity hash of the original
├── 📁 output/
│   ├── profile-report.json           # machine-readable profile
│   ├── profile-report.csv            # flat summary
│   └── validation-results.csv        # expected vs observed vs evidence
├── 📁 tests/                     # synthetic edge-case inputs
├── 📁 logs/                      # captured run output
├── 📁 reference/                 # supplied reference profile (for cross-check T07)
└── 📁 docs/
    └── PROFILE_REPORT.md         # full written report
```

---

## 🧠 Design Decisions & Assumptions

1. **Timestamps are UTC** in `YYYY-MM-DDTHH:MM:SSZ` format. Anything else is *reported*, never silently converted.
2. **Blank = empty or whitespace-only.** Blanks are counted, **never imputed**.
3. **Keys are exact, case-sensitive text.** IDs are preserved as strings.
4. **The profiler is read-only.** It never modifies the input; a separate working copy is used.
5. **No unit is assumed for `amount`.** The data dictionary doesn't define one.

---

## ⚠️ Limitations

- Findings apply only to this **160-row synthetic** file. The "hourly, no gaps" pattern is a property of the sample, not a guarantee for real feeds.
- Business rules (e.g. `amount > 0`, allowed `status` values) are **not checked** because the dictionary doesn't define them.
- Timestamps with offsets (e.g. `+05:30`) are rejected by the strict parser and would be flagged.
- The file is loaded fully into memory, which is fine at this size but not designed for very large files.

---

## 🛠️ Built With

- 🐍 **Python 3** — `csv`, `json`, `collections`, `datetime` (standard library only)
- 🖥️ Works on **Windows, macOS, and Linux**

---

## 👤 Author

**Priyam Kumari** · Data Engineering Intern
🔗 [LinkedIn](https://www.linkedin.com/in/your-profile) · 💻 [GitHub](https://github.com/your-username)

---

<div align="center">

⭐ If this helped you, consider giving the repo a star!

*Project-based learning task · Synthetic data only*

</div>
