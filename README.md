# Chez Insight

**[Open the live Streamlit demo](https://chez-insight.streamlit.app/)** · [View test runs](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml)

[![Live demo](https://img.shields.io/badge/Streamlit-Live_demo-00736B?logo=streamlit&logoColor=white)](https://chez-insight.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Node](https://img.shields.io/badge/Node.js-22-417E38?logo=nodedotjs&logoColor=white)](package.json)
[![CLI tests](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml)

Chez Solutions built this retail finance demo to explore how order profitability, inventory and supplier terms affect cash. The dataset contains 80,000 fictional orders across five brands and two years. All figures are in GBP excluding VAT.

## Business problem

Which orders lose money after delivery, fees, advertising and expected returns? How much stock would a growth plan require? Which differences still need investigation before close? The demo uses one order population to explore these questions across five brands.

## Current architecture

[engine.py](engine.py) generates the orders and calculates the financial measures. [app.py](app.py) applies the year and brand filters and presents nine Streamlit screens.

```mermaid
flowchart TD
    A[Synthetic orders and cost assumptions] --> B[Order economics]
    B --> C[Selected year and brand]
    C --> D[Group performance]
    C --> E[Order margins and Pricing lab]
    C --> F[Inventory and Procurement]
    C --> G[Seven simulated reconciliations]
    G --> H[Reconciliation and Close review]
    D --> I[Growth and cash]
    J[Original £50m scenario] --> I
    D --> K[Finance desk]
    K -.-> L[Optional AI commentary]
```

The original growth case uses fixed starting assumptions. The dynamic case uses the selected sales and margins. AI commentary requires a configured endpoint and a user action. Python calculates the figures independently of the AI service.

## Financial Rules and Verification Framework

| Area | Rule | Verification |
| --- | --- | --- |
| Population | 80,000 unique orders across 1,500 SKUs | Check order count, unique IDs and SKU count |
| Sales | List price less discount | Tie annual totals to the generation targets of £30.1m for 2025 and £34.3m for 2026 |
| Profitability | Gross profit = sales less product and inbound costs. Contribution deducts delivery, fees, ads and expected returns. Modelled EBITDA deducts allocated overhead. | Recalculate each order's EBITDA from the underlying components within £0.005 |
| Reconciliation | Gap = posted less expected, compared in integer pence | Check 23 seeded differences per rule, gap values, a clean sample and a filtered sample |
| Working capital | Inventory + receivables − payables, using a 365-day year | Check funding arithmetic and the effect of changing inventory days |

See [financial tests](tests/test_finance.py) and [screen tests](tests/test_app.py). The seven comparisons cover delivered sales, settlements, warehouse issues, purchase orders, advertising, returns and EBITDA. The demo copies expected values and injects differences. This tests exception handling. Independent source agreement requires separate source records.

**Close review** requires a note to record a decision. Marking a difference reviewed leaves it outstanding. The close warning is advisory and the demo cannot lock an accounting period.

## Try a decision

1. In **Group performance**, select a year and brand. Find loss-making orders in **Order margins** and test a price change in **Pricing lab**.
2. In **Growth & cash**, use the selected sales and margins or switch on **Original £50m case**. At 40% gross margin, moving from 90 to 70 inventory days reduces the target inventory requirement by £1.64m. This compares two growth plans, not cash released from existing stock.
3. In **Reconciliation**, review a seeded difference and export the CSV. **Close review** keeps unresolved differences visible. Review notes expire with the session.

## Run the CLI tests

From the repository root, use Python 3.12 in an activated virtual environment and Node.js 22.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -v
npm ci --ignore-scripts
npm test
```

| Command | Coverage |
| --- | --- |
| `python -m pytest -v tests/test_finance.py` | Nine checks for population, sales, EBITDA, reconciliation and funding |
| `python -m pytest -v tests/test_app.py` | Nine Streamlit screens, dashboard navigation and integrated growth |
| `npm test` | Standalone simulator result, 90-day comparison and reset in jsdom |

[GitHub Actions](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml) runs both jobs on pushes, pull requests and manual dispatch. Expand the pytest step for named results or download the pytest-results XML artifact. These checks do not test browser layout or external AI services.

## Run the app locally

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The demo runs without credentials. The simulator also works offline by opening Growth.html. The annual cash estimate excludes taxes, financing and timing within the year. Reconciliation records are simulated and no accounting entries are posted.

## Target production architecture

The following design is a roadmap. Live connectors, independent source validation and persistent approvals are outside the current demo.

```mermaid
flowchart TD
    A[Stores and marketplaces] --> E[Import and validate source totals]
    B[Warehouse and inventory] --> E
    C[Accounting and ERP] --> E
    D[Marketing and payments] --> E
    E --> F[Financial rules and verification]
    F --> G[Commercial intelligence]
    F --> H[Financial control]
    F --> I[Working capital]
    H --> J[Exception evidence and sign-off]
    G --> K[Executive dashboard]
    J --> K
    I --> K
    K -.-> L[Optional AI commentary]
```

Before operational use, reject incomplete or duplicate imports, reconcile independent records, retain reviewer evidence and require successful retesting before close approval.
