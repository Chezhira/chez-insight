# Chez Insight
A Streamlit retail finance demo from Chez Solutions. Explore 80,000 simulated orders, investigate ledger exceptions and test how growth changes cash requirements.

Start in **Group performance**, choose a brand, then open **Growth & cash**. The selected orders determine starting sales and margins. Switch on **Original £50m case** and move inventory from 90 days to 70 to see £1.64m less funding required at target sales.

## Run locally
Use Python 3.12 in a virtual environment.

```sh
pip install -r requirements.txt
python test_demo.py
streamlit run app.py
```

[Development history and assumptions](Development.md) · Synthetic data only. Review notes last for the current session. No external services required.
