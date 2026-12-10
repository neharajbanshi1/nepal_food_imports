# A farming country that buys its vegetables

Nepal grows onions, garlic and rice, yet it imports more of them almost every year.
Using 11 years of Nepal's customs records, I looked at how much these imports depend
on decisions made across the border.

**▶ [Open the interactive notebook](https://molab.marimo.io/github/neharajbanshi1/nepal_food_imports/blob/main/nepal_food_imports.py/wasm)**

## What I found

- **Onions:** India's 2023–24 onion export ban cut Nepal's onion imports by about two-thirds in one year.
- **Garlic:** for one year, Nepal became a transit route for Chinese garlic headed to India.
  Imports tripled while the price per kg barely moved, then fell back once Nepal tightened the rules.
- **Rice:** while India restricted rice exports, Nepal's milled rice imports fell 83%.
  Non-basmati rice dropped sharply; basmati, which wasn't banned, barely changed.

## How I did it

1. Loaded the full customs dataset (427,333 rows) into SQLite and explored it in DBeaver.
2. Wrote SQL queries (CTEs, CASE, GROUP BY) to compare value, quantity and price per kg by year and country.
3. Checked my numbers against published news reports and looked up the trade policies behind each change.
4. Built the notebook in [marimo](https://marimo.io) with DuckDB and Altair charts.

## Files

| File | What it is |
| --- | --- |
| `nepal_food_imports.py` | The marimo notebook: queries, charts and findings |
| `food_imports.csv` | Onion, garlic and rice imports extracted from the full dataset |
| `__marimo__/session/` | Saved notebook outputs, so the preview shows charts |

## Data

[Harmonised Nepal Customs Trade Records, FY 2071/72–2082/83](https://data.mendeley.com/datasets/89cjvbr8hx)
(Department of Customs, Nepal; CC BY 4.0). Values are in Nepali rupees, not adjusted for inflation.
News and policy sources for each finding are listed at the end of the notebook.
