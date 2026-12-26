# Chez Insight

**[Open the live Streamlit demo](https://chez-insight.streamlit.app/)** · [View test runs](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml)

[![Live demo](https://img.shields.io/badge/Streamlit-Live_demo-00736B?logo=streamlit&logoColor=white)](https://chez-insight.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Node](https://img.shields.io/badge/Node.js-22-417E38?logo=nodedotjs&logoColor=white)](package.json)
[![CLI tests](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Chezhira/chez-insight/actions/workflows/ci.yml)

Chez Solutions built this retail finance demo to explore how order profitability, inventory and supplier terms affect cash. The dataset contains 80,000 fictional orders across five brands and two years. All figures are in GBP excluding VAT.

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

## Financial tables

Use **Table units** to switch between actuals, thousands and millions. Parentheses indicate deductions or negative balances. A dash represents zero at the displayed precision. Margin totals use total contribution divided by total net revenue. The Excel report retains numeric GBP values and the CSV contains raw source signs. For more than 500 rows, sorting is per page and downloads cover the entire selection.
