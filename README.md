# Weather Detection (Streamlit)

A small Streamlit website that finds a city and displays current weather plus a 5-day forecast. It uses the free Open-Meteo geocoding and forecast APIs; no API key is required.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens the app in your browser. Internet access is required.

## Deploy

Push this folder to a GitHub repository, then create an app on [Streamlit Community Cloud](https://share.streamlit.io/) and select `app.py`.

## Files

- `app.py` — Streamlit application
- `requirements.txt` — Python dependencies
- `.gitignore` — files Git should ignore
