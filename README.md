# 🧠 LegacyOS — WorkBrain

> Every employee leaves. Their knowledge doesn't.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Logo
Logo is already included at `assets/logo.png` (purple bridge night scene).
To replace it, save your own image as `assets/logo.png`.

## Structure
```
legacyos/
├── app.py                  ← Everything in ONE file
├── requirements.txt
├── .streamlit/config.toml
├── assets/logo.png         ← LegacyOS bridge logo
└── README.md
```

## Deploy (Streamlit Cloud)
1. Push to GitHub
2. share.streamlit.io → New app → select repo
3. Main file: `app.py` → Deploy