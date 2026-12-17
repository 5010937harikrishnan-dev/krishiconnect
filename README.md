# KrishiConnect — Karnataka Agricultural Marketplace Prototype

A local demonstration website built with HTML, CSS, JavaScript, Python Flask and SQLite.

## Included features

- Professional responsive homepage with latest-update / price snapshot area.
- Public guest crop-price explorer with district and crop filters.
- Per-kilogram and per-quintal (bulk reference) pricing.
- Demo Google-style sign-in form that creates a profile in SQLite.
- Farmer / Seller and Market Buyer workspaces.
- Farmer crop listings with quantity, asking price and optional bulk quote.
- Buyer search of available crop listings and purchase offers.
- Farmer can accept or decline pending offers.
- SQLite database is created automatically on first run.
- Profile view and workspace switching.

## Important demo limitations

- The Google-style sign-in is **simulated**. It does not connect to Google OAuth, verify Gmail ownership, or authenticate a real Google account.
- All market price values and seeded crop listings are **fictional sample data**. They are clearly labelled as demo data. Do not use them for real buying or selling decisions.
- The prototype does not process payments, arrange transport, verify identities, or create legally binding contracts.
- SQLite data is stored locally in `krishiconnect.db` and is intended for a single-machine demo.

## Requirements

- Python 3.10 or later
- pip

Node.js is not required for this Flask version because the frontend uses plain HTML, CSS and JavaScript.

## Run on Windows (VS Code terminal / PowerShell)

Open the `KrishiConnect` folder in VS Code, then run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks virtual-environment activation, use Command Prompt terminal instead:

```cmd
.venv\Scripts\activate.bat
```

Then install requirements and run the app.

Open this address in your browser:

`http://127.0.0.1:5000`

Stop the local server with `Ctrl + C`.

## Suggested demo walkthrough

1. Open the homepage and use **Explore as guest** to inspect sample prices.
2. Click **Sign in** and enter a demo name, email, district and address.
3. Choose **Farmer / Seller**.
4. Publish a crop listing (for example, Tomato, 500 kg, ₹20/kg).
5. Sign out and create another demo profile with a different email.
6. Choose **Market Buyer**, browse listings and send an offer.
7. Sign back in as the farmer and accept or decline the offer.

To test buyer/seller workflows, use two different email addresses because each profile has one selected role at a time.

## Project structure

```text
KrishiConnect/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── krishiconnect.db          # generated automatically on first run
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── prices.html
│   ├── choose_role.html
│   ├── farmer_dashboard.html
│   ├── buyer_dashboard.html
│   └── profile.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## Before any public deployment

- Replace demo sign-in with real Google OAuth / Firebase Authentication.
- Add CSRF protection, secure session configuration, environment-based secret keys and production server settings.
- Connect to a reliable official market-price source and retain source timestamps.
- Add identity / business verification, privacy controls, reporting and abuse prevention.
- Add transaction, delivery, payment and dispute workflows only after legal and operational review.
- Never present sample data as live data.
