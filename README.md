# FUTURE_DS_01 — Business Sales Performance Analytics

Task 1 of the **Future Interns Data Science & Analytics** programme.

An end-to-end sales analytics project on the Superstore retail dataset — from raw, deliberately messy data through cleaning, exploratory analysis, a four-panel dashboard, and a client-ready report.

---

## What this project answers

Four questions Future Interns asked Task 1 to address, plus one diagnostic deep-dive added along the way:

1. **Revenue trends** — is the business growing? Is there seasonality?
2. **Top products** — what drives revenue, and are top sellers actually profitable?
3. **High-value categories** — which categories and sub-categories punch hardest?
4. **Regional performance** — where does the business win and lose?
5. **Discount diagnostic (bonus)** — *why* is profit lagging sales across all four dimensions?

The headline finding: **revenue is growing steadily with reliable Q4 holiday peaks, but margin leaks from specific pockets — Tables, Bookcases, the Central region, and discounts above 30% — that are individually identifiable and individually fixable.**

---

## Dashboard

![Sales Performance Dashboard](outputs/dashboard.png)

The four panels: regional sales vs profit, total profit by sub-category, monthly revenue trend over four years, and average order profit per discount tier.

---

## Key findings at a glance

- The **West** and **East** regions lead on both sales and profit. **Central** ranks third by sales but *last* by profit — South does less revenue but converts more of it to margin.
- Several top-revenue products are unprofitable. The **Lexmark MX611 printer** earns $16,830 in sales but loses **$4,590**.
- **Furniture** sells almost as much as Technology but keeps only one-eighth of Technology's profit — because two of its four sub-categories (**Tables** at −$16,791 and **Bookcases** at −$3,435) actively lose money.
- Revenue grows year-over-year from ~$81K peak months in 2014 to **$106,532 in November 2017** (the dataset's highest month). Q4 holiday peaks are consistent across all four years.
- **Discounts above 30% sell at a loss** — orders in the High (31–50%) tier average **−$144** profit per order.
- But the relationship isn't universal: **Binders** has the highest average discount of any sub-category (0.37) and stays comfortably profitable. Heavy discounts are dangerous specifically on expensive, low-margin items like Tables.

Full reasoning, numbers, and recommendations are in [`outputs/Task1_Report.docx`](outputs/Task1_Report.docx).

---

## How to run

### Prerequisites
- Python 3.13
- A virtual environment is recommended

### Setup
```bash
pip install pandas matplotlib seaborn numpy openpyxl jupyter
```

### Run order
```bash
# 1. Inspect, clean, and export the cleaned dataset
jupyter notebook notebooks/01_inspect.ipynb

# 2. Run the full analysis and generate the dashboard
jupyter notebook notebooks/02_analysis.ipynb
```

`01_inspect.ipynb` reads `data/Superstore_messy.csv`, runs a diagnostic report,
cleans the data, and writes `data/Clean_Superstore.csv`.
`02_analysis.ipynb` reads the cleaned file, runs all five analyses, and
saves the dashboard to `outputs/dashboard.png`.

---

## Repository structure

```
FUTURE_DS_01/
├── data/
│   ├── Superstore_messy.csv      # Raw input — deliberately messy for cleaning practice
│   └── Clean_Superstore.csv      # Output of 01_inspect, input to 02_analysis
├── notebooks/
│   ├── 01_inspect.ipynb          # Inspection + cleaning workflow
│   └── 02_analysis.ipynb         # Analysis + dashboard generation
├── utilities/
│   ├── cleaning.py               # Reusable inspection & cleaning functions
│   └── analyze.py                # Reusable analysis functions + dashboard builder
├── outputs/
│   ├── dashboard.png             # Final 4-panel dashboard
│   └── Task1_Report.docx         # Client-ready analytics report
└── README.md
```

---

## Data quality — what was cleaned

The input file (`Superstore_messy.csv`) was deliberately seeded with realistic
problems. Cleaning resolved six issues before analysis:

| Issue | Volume | Resolution |
|---|---|---|
| Exact duplicate rows | 21 | `drop_duplicates()` |
| Missing `Sales` values | 208 (2.1%) | Rows dropped — inventing values would inflate the headline revenue figure |
| Missing `Postal Code` | 300 | Filled with `"Unknown"` — Postal Code is an identifier, not a measure |
| Inconsistent casing in Region, Ship Mode, Category | ~15% of rows | `.str.strip().str.title()` on an allowlist of categorical columns only |
| Mixed date formats in `Order Date` | ~20% of rows | `pd.to_datetime(format="mixed")` — safe per-row parsing |
| Whitespace padding in categorical columns | ~5% of rows | Stripped via the same allowlist |

After cleaning: **9,787 rows** of trustworthy data across **2014–2017**.

---

## Analytical approach

Each analysis is a reusable function in `utilities/analyze.py`. The
pattern is consistent throughout: `groupby` the relevant dimension, aggregate
sales / profit / count with named aggregations, sort the result for readability.
Two things were intentional choices:

- **Sales and profit are reported side by side everywhere.** The most
  important pattern in this dataset is the divergence between revenue and
  margin, so any analysis that reports one without the other misses the story.
- **Findings are stacked, not separate.** The discount diagnostic (Finding 5)
  is what links the four required deliverables into one causal narrative —
  margin leaks aren't random, they cluster around heavy discounting on
  expensive low-margin items.

---

## Recommendations (summarised from the report)

1. **Cap discounts on Tables and Bookcases at 20%** — addresses the largest single source of margin leakage.
2. **Require sign-off on any discount above 30%** — the data shows this is the threshold where the average order becomes unprofitable.
3. **Audit the Central region** for excessive discounting or unfavourable product mix.
4. **Re-evaluate loss-leading top sellers** like the Lexmark MX611 — if they're not driving profitable adjacent purchases, their pricing should be revisited.

---

## Tech stack

- **pandas** — data manipulation, cleaning, aggregation
- **matplotlib** + **seaborn** — visualisation and the 2×2 dashboard
- **numpy** — supporting calculations
- **Jupyter** — notebook workflow

---

## Limitations & next steps

This analysis is scoped to sales performance and discounting. It does not
cover customer-level behaviour (lifetime value, segments, repeat purchase
patterns), shipping costs as a margin driver, returns/refunds, or trends in
product cost over time. The natural follow-up — customer retention and
segmentation — is **Task 2** of this internship.

---

*Project completed as part of the Future Interns Data Science & Analytics
internship. Submission: `FUTURE_DS_01`.*