# Card Optimizer India — GitHub MVP

## MVP requirements
- Local card wallet: select multiple cards and persist them in browser storage.
- Merchant search and likely MCC.
- Manual MCC override using actual statement MCC.
- Direct merchant rules AND MCC rules.
- Online/offline/partner-app channel rules.
- Cashback/points/discount value calculation.
- Your-wallet ranking.
- Wider-market ranking.
- ₹ opportunity gap when a market card beats the wallet.
- Confidence tagging.
- Source URL per card.

## Data
The MVP contains a structured catalogue of major Indian cards and issuer-source URLs. It is **not yet every card in India**. The schema is designed so the catalogue can be expanded without changing the app.

## Run
pip install -r requirements.txt
streamlit run app.py

## Deploy
Push this repository to GitHub and deploy `app.py` with Streamlit Community Cloud.
