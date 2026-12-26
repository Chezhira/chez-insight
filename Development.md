# Chez Insight · Development record
**Chez Solutions | Release 1.0 | 26 December 2026**

## Purpose and demonstration

Show how a finance lead can connect buying, pricing and cash decisions to order records and exception handling. All records are fictional. The £34.3m sales anchor and £50m ambition are inspired by the [Bed Kingdom recruitment page](https://jobs.bedkingdom.co.uk/). The margins, balance assumptions and results are invented. This is an independent demonstration.

1. Open Growth.html in a browser. Set stock days to 90, then return to 70. At £50m sales and 40% gross margin, the difference is £30m × 20 / 365 = £1.644m. This is funding avoided relative to the 90-day plan. Inventory still rises from £5.075m at base to £5.753m. Ask buying to test lead times and service levels before reducing cover.
2. In Group performance, compare contribution with EBITDA. In Order margins select Order and loss-making orders. Choose a corresponding SKU in Pricing lab and stress price and freight. Check whether volume and delivery capacity make the proposal realistic.
3. Open Reconciliation. Pick a difference, record a reference such as DEMO-001 and a reason, then export the register. Close review stays on hold while the source difference remains. Reloading the session clears reviews.

## Run and reproduce

Extract the ZIP. On Windows with Python 3.12 and the Python launcher installed, open Start.cmd. It creates a local virtual environment, installs packages from the internet and starts Streamlit. Stop with Ctrl+C. For manual installation in an activated Python 3.12 environment run these commands in the extracted folder.

```sh
python -m pip install -r requirements.txt
python test_demo.py
python -m streamlit run app.py
```

For the optional JavaScript regression test install Node.js, run `npm install --no-save jsdom@24` and then `node test_growth.cjs`. The HTML calculator itself has no dependencies.

## Implementation history and design decisions

| Stage | Implementation | Decision and consequence |
|---|---|---|
| 01 · Data | engine.py model() uses NumPy seed 42 and pandas | Regenerate a small fixture locally without credentials or database setup. Streamlit caches the frame. No live connectors or DuckDB in this release. |
| 02 · Economics | Compute each order before aggregation | Every order has one delivered unit. Annual price scaling forces sales to £30.1m and £34.3m. Similar volumes mean year-on-year margin improvements are partly mechanical. |
| 03 · Controls | checks() compares seven simulated feeds in integer pennies | Switched from row positions to stable order IDs so filtering does not move differences to another order. Posted records are copies with seeded offsets, so tests validate detection logic only. |
| 04 · Interface | app.py uses sidebar filters and Plotly | The growth case has separate assumptions and uses the same local HTML in Streamlit and offline. Replaced the deprecated embed API with st.iframe during testing. |
| 05 · Review | Session dictionary keyed by order | A single injected issue per affected order permits this key. Multiple issues per order will need a compound key, dated history and reviewer identity. |
| 06 · Commentary | Finance desk ranks local aggregates | Three predefined questions work offline. Optional model commentary is separate from calculations. |

## Data and calculation register

- **Order** is the unique identifier 10001–90000. Date covers 2025–2026. SKU 0–1499 maps to one of five brands, fifty suppliers and two warehouses. Channel, region, campaign and carrier are simulated dimensions. Monetary inputs are pounds excluding VAT. Calculations retain floating precision except for control comparisons. CSV displays rounded amounts.
- **Gross profit** equals list less discounts, product and inbound cost. Contribution deducts delivery, channel fees, marketing and an assumed return cost. EBITDA deducts £95 per order in 2025 and £110 in 2026. This allocation is a management estimate. Expected return costs are simplified and do not model refund liabilities or returned stock assets.
- **Pricing** changes sales, percentage fees and return costs proportionately. Delivery changes independently. Required orders equal original total contribution divided by revised positive unit contribution, rounded up. Break-even acquisition cost adds current ad spend back to revised unit contribution.
- **Inventory** uses a generated ending quantity of 1 + (SKU × 17 modulo 19). Target units equal annual units × target days / 365 rounded up. Positive surplus times unit landed cost gives excess exposure. Shortfalls give reorder units. No seasonality, lead time, stock ageing or valuation impairment test is included.
- **Procurement** compares delivered landed costs with a hypothetical supplier budget factor of 94% to 104%. It cannot establish actual vendor performance.
- **Growth** uses cost of sales = sales × (1 − gross margin). Operating funding = inventory + receivables − payables. Inventory and payables use daily cost of sales. Receivables use daily revenue. Cash proxy = target EBITDA − change in operating funding − capex. EBITDA margin is independently entered. This annual sensitivity excludes interest, taxes, debt flows and timing within the year. It is not a rolling treasury forecast.
- **Controls** compare sales, sales less fees, landed issues, PO costs, advertising, expected return cost and estimated EBITDA with simulated postings. Residues 0–6 of (Order − 10001) modulo 3500 trigger alternating signed offsets of £12.50 through £87.50. Gap = posted less expected. Review by rule to avoid double counting economic effects. Never book these differences.

## Verification record

Python 3.12 with direct dependencies pinned in requirements.txt. Automated checks passed on 26 December 2026.

| Test | Result |
|---|---|
| Population and keys | 80,000 unique orders and 1,500 SKUs |
| Annual sales | Both targets reproduced within numeric tolerance |
| Order-level EBITDA | Recomputed from components across all rows |
| Seeded differences | 161 distinct exception orders across both years |
| Growth | Python comparison rounded to £1.64m. jsdom verified initial display, 90-day zero difference and reset to 70 days |
| UI | Streamlit AppTest opened all nine default views without exceptions |

Chromium executable unavailable. Visual layout, Windows launcher, external model, full interaction matrix and hosted deployment remain unverified. No production data was used. This is a management prototype with no claim of IFRS compliance or audit assurance.

## Configuration and next release

Optional environment variables AI_URL, AI_MODEL and AI_KEY select an HTTPS chat-completions endpoint with a compatible response. Keep credentials out of the repository. Clicking the commentary button sends the question and up to five synthetic aggregate rows. No provider configured or called in testing.

Before deployment with real information, define source contracts, validate cut-off and returns with finance, use decimal amounts, reconcile independent source totals, add access controls and immutable review history, and test duplicate, missing, late and corrected transactions. Add a weekly cash schedule and bank reconciliation before relying on liquidity conclusions. For each release record date, changed assumptions, test evidence, unresolved issues and reviewer sign-off.

## Release 1.1 · Integrated planning
The native Streamlit Growth & cash view replaces the iframe. Selected sales and weighted margins set the baseline. Brand targets default to 20% growth, group targets to £50m. Stock and payment days remain planning assumptions. The fixed preset overrides brand and year and reproduces the offline example. The export compares base and planned balances in pounds. AppTest checks brand selection and the £1.64m comparison.
