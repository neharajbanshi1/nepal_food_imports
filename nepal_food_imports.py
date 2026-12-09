# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "altair",
#     "duckdb",
#     "marimo",
#     "pandas",
# ]
# ///
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="A farming country that buys its vegetables")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import altair as alt

    GREY = "#B4B2A9"
    BLUE = "#378ADD"
    return BLUE, GREY, alt, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # A farming country that buys its vegetables

    **Nepal grows onions, garlic and rice, yet it imports more of them almost every year.**
    This notebook looks at eleven years of Nepal's customs records to ask three questions:

    1. How much does Nepal depend on India for onions?
    2. Why did garlic imports suddenly explode in one year?
    3. What happened to rice imports when India restricted rice exports?

    **Short answer:** Nepal's imports of these foods are shaped less by what Nepalis eat
    than by decisions made across the border.

    **Data:** [Harmonised Nepal Customs Trade Records, FY 2071/72–2082/83](https://data.mendeley.com/datasets/89cjvbr8hx)
    (Department of Customs, Nepal; CC BY 4.0). I loaded the full file into SQLite and exported
    only onion, garlic and rice imports into `food_imports.csv` for this notebook.

    **Units:** `value` is in thousands of rupees. 1 crore = `value / 10,000`; 1 arba = 100 crore.
    Nepal's fiscal year runs mid-July to mid-July, so 2080/81 = July 2023 to July 2024.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Setup

    One row of the data = one product, in one fiscal year, at one level. Customs publishes
    every import twice: once **by product** (`level = 'commodity'`) and once **by product and
    country** (`level = 'partner'`). Adding up both would count every rupee twice, so I split
    them into two tables first.
    """)
    return


@app.cell
def _(mo):
    csv_path = str(mo.notebook_dir() / "food_imports.csv")
    return (csv_path,)


@app.cell
def _(csv_path):
    import duckdb

    # An in-memory DuckDB database: like nepal_food.db in DBeaver, but built fresh each run
    con = duckdb.connect()

    # The full export. hs8 is read as text so codes keep their leading zero (07032000, not 7032000)
    con.execute(f"""
        CREATE TABLE trade AS
        SELECT *
        FROM read_csv('{csv_path}', types = {{'hs8': 'VARCHAR', 'fy': 'VARCHAR'}})
    """)

    # Totals by product only (no double counting)
    con.execute("""
        CREATE VIEW imports AS
        SELECT fy, fy_start, hs8, product, qty, value
        FROM trade
        WHERE level = 'commodity'
    """)

    # Totals by product and country
    con.execute("""
        CREATE VIEW imports_by_country AS
        SELECT fy, fy_start, hs8, product, partner, qty, value
        FROM trade
        WHERE level = 'partner'
    """)
    return (con,)


@app.cell
def _(con):
    con.sql("SELECT COUNT(*) AS rows FROM trade").df()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Quick check:** quantities should be in kilograms before I convert them to tonnes.
    """)
    return


@app.cell
def _(con):
    _units = con.sql("""
        SELECT unit_std, COUNT(*) AS rows
        FROM trade
        GROUP BY unit_std
        """).df()
    _units
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Finding 1: one Indian decision cut Nepal's onion imports by two-thirds

    The 6-digit code `070310` is onions and shallots.
    """)
    return


@app.cell
def _(con):
    onions = con.sql("""
        SELECT fy,
               ROUND(SUM(value) / 10000.0, 1) AS rs_crore
        FROM imports
        WHERE hs8 LIKE '070310%'
        GROUP BY fy, fy_start
        ORDER BY fy_start
        """).df()
    onions
    return (onions,)


@app.cell(hide_code=True)
def _(BLUE, GREY, alt, onions):
    _base = alt.Chart(onions).encode(
        x=alt.X("fy:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("rs_crore:Q", title="Rs crore", axis=None),
        tooltip=[alt.Tooltip("fy:O", title="Fiscal year"), alt.Tooltip("rs_crore:Q", title="Rs crore")],
    )
    _bars = _base.mark_bar(size=34).encode(
        color=alt.condition(alt.datum.fy == "2080/81", alt.value(BLUE), alt.value(GREY))
    )
    _labels = _base.mark_text(dy=-8).encode(text=alt.Text("rs_crore:Q", format=",.0f"))
    (_bars + _labels).properties(
        width="container",
        height=300,
        title=alt.Title(
            "Onion imports fell by two-thirds in the year India banned onion exports",
            subtitle="Nepal's onion imports, Rs crore per fiscal year · blue = 2080/81, India's ban ran Dec 2023 to May 2024",
            anchor="start",
        ),
    ).configure_view(stroke=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In 2080/81 (July 2023 to July 2024), Nepal imported Rs 215 crore of onions, down from
    Rs 675 crore the year before. India banned onion exports from 8 December 2023 to
    4 May 2024. India's own figures show its onion exports to Nepal falling from
    1.76 lakh tonnes in 2022–23 to 0.81 lakh tonnes in 2023–24. Once the ban lifted,
    imports bounced back to a record Rs 798 crore in 2082/83.

    **What it means:** Nepal has no buffer. When India stops selling onions, Nepal's supply shrinks with it.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Finding 2: for one year, Nepal became a garlic transit route

    Garlic (`070320`) went from about Rs 54 crore to Rs 675 crore in rupee terms. Rupee value can
    rise because you buy **more**, or because each kg costs **more**, so first I separate the two.
    """)
    return


@app.cell
def _(con):
    garlic = con.sql("""
        SELECT fy,
               ROUND(SUM(value) / 10000.0, 1)           AS rs_crore,
               ROUND(SUM(qty) / 1000.0, 0)              AS tonnes,
               ROUND(SUM(value) * 1000.0 / SUM(qty), 1) AS rs_per_kg
        FROM imports
        WHERE hs8 LIKE '070320%'
        GROUP BY fy, fy_start
        ORDER BY fy_start
        """).df()
    garlic
    return (garlic,)


@app.cell(hide_code=True)
def _(BLUE, GREY, alt, garlic):
    _base = alt.Chart(garlic).encode(x=alt.X("fy:O", title=None, axis=alt.Axis(labelAngle=0)))
    _bars = _base.mark_bar(size=34).encode(
        y=alt.Y("tonnes:Q", title="Tonnes imported"),
        color=alt.condition(alt.datum.fy == "2081/82", alt.value(BLUE), alt.value(GREY)),
        tooltip=[alt.Tooltip("fy:O", title="Fiscal year"), alt.Tooltip("tonnes:Q", title="Tonnes", format=",.0f")],
    )
    _price = _base.mark_line(point=alt.OverlayMarkDef(color="#444441"), color="#444441").encode(
        y=alt.Y("rs_per_kg:Q", title="Import price, Rs per kg"),
        tooltip=[alt.Tooltip("fy:O", title="Fiscal year"), alt.Tooltip("rs_per_kg:Q", title="Rs per kg")],
    )
    alt.layer(_bars, _price).resolve_scale(y="independent").properties(
        width="container",
        height=300,
        title=alt.Title(
            "Garlic tonnes tripled in 2081/82 while the price per kg barely moved",
            subtitle="Bars: tonnes imported (left axis) · line: import price per kg (right axis)",
            anchor="start",
        ),
    ).configure_view(stroke=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The jump was in **quantity**, not price. So where did the garlic come from?
    """)
    return


@app.cell
def _(con):
    garlic_by_country = con.sql("""
        SELECT fy,
               CASE WHEN partner = 'China' THEN 'China'
                    WHEN partner = 'India' THEN 'India'
                    ELSE 'Other' END             AS source,
               ROUND(SUM(value) / 10000.0, 1)    AS rs_crore
        FROM imports_by_country
        WHERE hs8 LIKE '070320%'
          AND fy >= '2072/73'   -- same years as the other charts
        GROUP BY fy, fy_start, source
        ORDER BY fy_start, rs_crore DESC
        """).df()
    garlic_by_country
    return (garlic_by_country,)


@app.cell(hide_code=True)
def _(BLUE, GREY, alt, garlic_by_country):
    alt.Chart(garlic_by_country).mark_bar(size=34).encode(
        x=alt.X("fy:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("sum(rs_crore):Q", title="Rs crore"),
        color=alt.Color(
            "source:N",
            title=None,
            scale=alt.Scale(domain=["China", "India", "Other"], range=[BLUE, GREY, "#D3D1C7"]),
            legend=alt.Legend(orient="top-left"),
        ),
        order=alt.Order("source:N"),
        tooltip=[alt.Tooltip("fy:O", title="Fiscal year"), "source:N", alt.Tooltip("rs_crore:Q", title="Rs crore")],
    ).properties(
        width="container",
        height=300,
        title=alt.Title(
            "Almost all of Nepal's garlic comes from China",
            subtitle="Garlic imports by country, Rs crore · 2075/76 has no by-country data",
            anchor="start",
        ),
    ).configure_view(stroke=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In 2081/82, Rs 670 of the Rs 675 crore came from China. Nepal didn't suddenly eat three
    times more garlic, and outside reporting explains where it went:

    - India has banned imports of Chinese garlic since 6 September 2005, after fungus was
      repeatedly found in shipments. Smuggling through Nepal was already being reported in 2015.
    - What changed in 2024 was the price gap. Indian farmers had moved to other crops after low
      garlic prices, a drought disrupted planting, and Indian prices reached about INR 500/kg in
      December 2024, inside Nepal's fiscal year 2081/82.
    - Nepal's Department of Customs said its own preliminary study found garlic being imported
      from China and smuggled to India, and in February 2025 Nepal tightened imports of Chinese garlic.

    **What it means:** customs data alone was enough to spot the pattern: a sudden jump in
    quantity, a flat price, and one source country.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Finding 3: India's rice restrictions cut Nepal's milled rice imports by 83%

    Rice (`1006`) is Nepal's biggest food import. It comes in four types, split by 6-digit code.
    """)
    return


@app.cell
def _(con):
    rice_by_type = con.sql("""
        SELECT fy,
               CASE SUBSTR(hs8, 1, 6)
                   WHEN '100610' THEN 'Paddy'
                   WHEN '100620' THEN 'Husked'
                   WHEN '100630' THEN 'Milled'
                   WHEN '100640' THEN 'Broken'
               END AS rice_type,
               ROUND(SUM(value) / 1000000.0, 2) AS rs_arba
        FROM imports
        WHERE hs8 LIKE '1006%'
        GROUP BY fy, fy_start, rice_type
        ORDER BY rice_type, fy_start
        """).df()
    rice_by_type
    return (rice_by_type,)


@app.cell
def _(con):
    rice = con.sql("""
        SELECT fy,
               CASE SUBSTR(hs8, 1, 6)
                   WHEN '100630' THEN 'Milled'
                   WHEN '100610' THEN 'Paddy'
               END AS rice_type,
               ROUND(SUM(value) / 10000.0, 1)           AS rs_crore,
               ROUND(SUM(qty) / 1000.0, 0)              AS tonnes,
               ROUND(SUM(value) * 1000.0 / SUM(qty), 1) AS rs_per_kg
        FROM imports
        WHERE SUBSTR(hs8, 1, 6) IN ('100630', '100610')
        GROUP BY fy, fy_start, rice_type
        ORDER BY rice_type, fy_start
        """).df()
    rice
    return (rice,)


@app.cell(hide_code=True)
def _(BLUE, GREY, alt, rice):
    _milled = alt.Chart(rice).transform_filter(alt.datum.rice_type == "Milled")
    _base = _milled.encode(
        x=alt.X("fy:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("tonnes:Q", axis=None),
        tooltip=[alt.Tooltip("fy:O", title="Fiscal year"), alt.Tooltip("tonnes:Q", title="Tonnes", format=",.0f")],
    )
    _bars = _base.mark_bar(size=34).encode(
        color=alt.condition(
            (alt.datum.fy == "2079/80") | (alt.datum.fy == "2080/81"), alt.value(BLUE), alt.value(GREY)
        )
    )
    _labels = _base.transform_calculate(k="datum.tonnes / 1000").mark_text(dy=-8).encode(
        text=alt.Text("k:Q", format=",.0f")
    )
    (_bars + _labels).properties(
        width="container",
        height=300,
        title=alt.Title(
            "Milled rice imports fell 83% while India restricted rice exports",
            subtitle="Nepal's milled rice imports, thousand tonnes · blue = years under India's restrictions (Sep 2022 to Sep 2024)",
            anchor="start",
        ),
    ).configure_view(stroke=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Nepal fiscal year | What India did |
    | --- | --- |
    | 2079/80 (Jul 2022 – Jul 2023) | 9 Sep 2022: banned broken rice exports and put a 20% duty on several types of rice |
    | 2080/81 (Jul 2023 – Jul 2024) | 20 Jul 2023: banned non-basmati white rice exports |
    | 2081/82 (Jul 2024 – Jul 2025) | 28 Sep 2024: lifted the ban, replacing it with a floor price |

    Milled rice fell from 528,375 tonnes in 2078/79 to 88,694 tonnes in 2080/81. The fall was in
    quantity: the import price per kg roughly doubled over the same years. These tonnes match what
    the Kathmandu Post reported from the same customs data.

    **Why did the price per kg double?** From 2079/80, customs labels milled rice as basmati
    (`10063010`) or other (`10063090`). India's ban covered non-basmati white rice, so I split the two.
    """)
    return


@app.cell
def _(con):
    basmati = con.sql("""
        SELECT fy,
               CASE hs8
                   WHEN '10063010' THEN 'Basmati'
                   WHEN '10063090' THEN 'Other milled rice'
               END AS kind,
               ROUND(SUM(qty) / 1000.0, 0)              AS tonnes,
               ROUND(SUM(value) * 1000.0 / SUM(qty), 1) AS rs_per_kg
        FROM imports
        WHERE hs8 IN ('10063010', '10063090')
          AND fy >= '2079/80'   -- the basmati label starts in 2079/80
        GROUP BY fy, fy_start, kind
        ORDER BY fy_start, kind
        """).df()
    basmati
    return (basmati,)


@app.cell(hide_code=True)
def _(BLUE, GREY, alt, basmati):
    alt.Chart(basmati).mark_bar(size=40).encode(
        x=alt.X("fy:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("tonnes:Q", title="Tonnes imported"),
        color=alt.Color(
            "kind:N",
            title=None,
            scale=alt.Scale(domain=["Other milled rice", "Basmati"], range=[BLUE, GREY]),
            legend=alt.Legend(orient="top", direction="horizontal", symbolType="square"),
        ),
        order=alt.Order("kind:N", sort="descending"),
        tooltip=[
            alt.Tooltip("fy:O", title="Fiscal year"),
            "kind:N",
            alt.Tooltip("tonnes:Q", title="Tonnes", format=",.0f"),
            alt.Tooltip("rs_per_kg:Q", title="Rs per kg"),
        ],
    ).properties(
        width="container",
        height=280,
        title=alt.Title(
            "The ban hit non-basmati rice; basmati barely moved",
            subtitle="Milled rice imports by kind, tonnes · basmati is labelled separately from 2079/80",
            anchor="start",
        ),
    ).configure_view(stroke=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Between 2079/80 and 2080/81, non-basmati milled rice fell from 174,242 to 39,707 tonnes (down 77%),
    while basmati went from 50,801 to 48,987 tonnes. Basmati costs more per kg (about Rs 127 against
    Rs 77 in 2080/81), so as it became more than half of what Nepal still imported, the average price
    per kg rose. The price jump reflects a change in **what** Nepal bought, not just higher prices.
    """)
    return


@app.cell(hide_code=True)
def _(BLUE, GREY, alt, rice):
    alt.Chart(rice).mark_line(point=True, strokeWidth=2.5).encode(
        x=alt.X("fy:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("tonnes:Q", title="Tonnes imported"),
        color=alt.Color(
            "rice_type:N",
            title=None,
            scale=alt.Scale(domain=["Milled", "Paddy"], range=[BLUE, GREY]),
            legend=alt.Legend(orient="top-left"),
        ),
        tooltip=[alt.Tooltip("fy:O", title="Fiscal year"), "rice_type:N", alt.Tooltip("tonnes:Q", title="Tonnes", format=",.0f")],
    ).properties(
        width="container",
        height=300,
        title=alt.Title(
            "Paddy imports grew five- to six-fold, while milled rice rose and fell with India's rules",
            subtitle="Milled rice vs unmilled paddy, tonnes per fiscal year",
            anchor="start",
        ),
    ).configure_view(stroke=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **What it means:** like onions, Nepal's main staple depends on India's export policy. When India
    restricts, Nepal's official imports collapse within the same fiscal year. Why paddy imports grew
    so much is still an open question.

    ## Caveats

    - **Yearly totals only.** The data can't show which months imports arrive.
    - **Rupees aren't adjusted for inflation.**
    - **Smuggling isn't in the data directly.** Finding 2 combines the data pattern with outside reporting.
    - **Official imports may understate what came in.** During India's rice ban, some Indian rice reached Nepal without passing through customs.

    ## What I'd look at next

    - Why unmilled paddy imports grew five- to six-fold.
    - What share of each food comes from India, year by year.
    - When Indian produce takes over Kalimati market, using the [Kalimati price dataset](https://opendatanepal.com/dataset/kalimati-tarkari-dataset).

    ## Sources

    - [India lifts all restrictions on onion exports](https://www.india.com/business/india-lifts-all-restrictions-on-onion-exports-amid-robust-produce-market-stability-6904367/): onion ban dates
    - [India Dept. of Consumer Affairs, 7 Aug 2024](https://consumeraffairs.nic.in/sites/default/files/07-Aug-2024.pdf): India's onion exports to Nepal
    - [Why is Chinese garlic being smuggled into India?](https://newbusinessage.com/article/why-is-chinese-garlic-being-smuggled-into-india) (New Business Age)
    - [Garlic smuggling to India behind surge in imports from China](https://newbusinessage.com/article/garlic-smuggling-to-india-behind-surge-in-imports-from-china-customs-department) (New Business Age)
    - [Govt restricts Chinese garlic imports following India's concerns](https://myrepublica.nagariknetwork.com/news/govt-restricts-chinese-garlic-imports-following-indias-concerns-48-58.html) (Republica)
    - [Govt directs agencies to stop illegal import of Chinese garlic](https://indiaseatradenews.com/?p=114189): ban date, 6 Sep 2005
    - [Chinese garlic poses threat to Indian spice trade](https://in.thedollarbusiness.com/news/chinese-garlic-poses-threat-to-indian-spice/26146) (July 2015)
    - [Rice eaters face rising prices after India strangles supply](https://kathmandupost.com/money/2022/09/25/rice-eaters-face-rising-prices-after-india-strangles-supply) (Kathmandu Post)
    - [Government lifts curb on non-basmati white rice exports](https://deccanherald.com/amp/story/india%2Fgovernment-lifts-curb-on-non-basmati-white-rice-exports-removes-floor-price-3245381) (Deccan Herald)
    - [India lifts export restrictions on rice](https://www.ifpri.org/blog/india-lifts-export-restrictions-on-rice/) (IFPRI)
    - [Rice prices on boil despite India removing export taxes](https://kathmandupost.com/money/2024/11/11/rice-prices-on-boil-despite-india-removing-export-taxes) (Kathmandu Post)
    """)
    return


if __name__ == "__main__":
    app.run()
