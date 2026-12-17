from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash
from functools import wraps
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "krishiconnect.db"

app = Flask(__name__)
app.secret_key = "change-this-demo-secret-before-deployment"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            district TEXT NOT NULL,
            address TEXT NOT NULL,
            role TEXT CHECK(role IN ('farmer','buyer')),
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER NOT NULL,
            crop TEXT NOT NULL,
            quantity_kg REAL NOT NULL,
            asking_price_kg REAL NOT NULL,
            bulk_price_quintal REAL,
            district TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL DEFAULT 'available',
            created_at TEXT NOT NULL,
            FOREIGN KEY(farmer_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            quantity_kg REAL NOT NULL,
            offer_price_kg REAL NOT NULL,
            message TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            FOREIGN KEY(listing_id) REFERENCES listings(id),
            FOREIGN KEY(buyer_id) REFERENCES users(id)
        );
        """)
        count = db.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
        if count == 0:
            # Clearly labelled fictional records for demonstrating the interface.
            farmer = db.execute(
                "INSERT OR IGNORE INTO users(name,email,phone,district,address,role,created_at) VALUES(?,?,?,?,?,?,?)",
                ("Demo Farmer", "demo.farmer@example.com", "9000000001", "Kolar",
                 "Demo Farm, Kolar, Karnataka", "farmer", datetime.now().isoformat(timespec="minutes"))
            )
            farmer_id = db.execute("SELECT id FROM users WHERE email='demo.farmer@example.com'").fetchone()["id"]
            sample = [
                ("Tomato", 2000, 20, 1850, "Kolar", "Freshly harvested, sorted produce."),
                ("Ragi", 800, 39, 3800, "Tumakuru", "Cleaned and packed in bulk bags."),
                ("Onion", 1500, 28, 2650, "Bengaluru Urban", "Good quality wholesale lot.")
            ]
            for crop, qty, price, bulk, district, desc in sample:
                db.execute("""INSERT INTO listings
                    (farmer_id,crop,quantity_kg,asking_price_kg,bulk_price_quintal,district,description,created_at)
                    VALUES(?,?,?,?,?,?,?,?)""",
                    (farmer_id,crop,qty,price,bulk,district,desc,datetime.now().isoformat(timespec="minutes")))


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to access that area.", "warning")
            return redirect(url_for("home"))
        return fn(*args, **kwargs)
    return wrapper


def current_user():
    if not session.get("user_id"):
        return None
    with get_db() as db:
        return db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()


@app.context_processor
def inject_user():
    return {"current_user": current_user(), "demo_mode": True}


@app.route("/")
def home():
    with get_db() as db:
        listings = db.execute("""
            SELECT l.*, u.name AS farmer_name
            FROM listings l JOIN users u ON u.id=l.farmer_id
            WHERE l.status='available' ORDER BY l.id DESC LIMIT 4
        """).fetchall()
    return render_template("index.html", listings=listings)


@app.route("/prices")
def prices():
    # Fictional sample prices; replace with an official feed before public use.
    data = [
        ("Tomato","Kolar APMC","Kolar",14,20,25,1850,"Today · Demo"),
        ("Onion","Yeshwanthpur APMC","Bengaluru Urban",18,28,34,2650,"Today · Demo"),
        ("Ragi","Tumakuru APMC","Tumakuru",32,39,44,3800,"Yesterday · Demo"),
        ("Potato","Hassan APMC","Hassan",16,22,27,2100,"Today · Demo"),
        ("Green chilli","Mandya APMC","Mandya",24,31,38,2950,"Yesterday · Demo"),
        ("Beans","Mysuru APMC","Mysuru",30,42,49,4050,"Today · Demo"),
    ]
    q = request.args.get("q","").strip().lower()
    district = request.args.get("district","")
    filtered = [p for p in data if (not q or q in p[0].lower() or q in p[1].lower())
                and (not district or district == "All Karnataka" or p[2] == district)]
    return render_template("prices.html", prices=filtered, q=q, district=district or "All Karnataka")


@app.route("/demo-signin", methods=["POST"])
def demo_signin():
    name = request.form.get("name","").strip()
    email = request.form.get("email","").strip().lower()
    phone = request.form.get("phone","").strip()
    district = request.form.get("district","").strip()
    address = request.form.get("address","").strip()
    if not name or not email or "@" not in email or not district or not address:
        flash("Please complete your name, valid email, district and address.", "error")
        return redirect(url_for("home"))
    with get_db() as db:
        existing = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if existing:
            db.execute("""UPDATE users SET name=?,phone=?,district=?,address=? WHERE id=?""",
                       (name,phone,district,address,existing["id"]))
            user_id = existing["id"]
        else:
            cur = db.execute("""INSERT INTO users(name,email,phone,district,address,created_at)
                VALUES(?,?,?,?,?,?)""",
                (name,email,phone,district,address,datetime.now().isoformat(timespec="minutes")))
            user_id = cur.lastrowid
    session["user_id"] = user_id
    flash("Demo profile created. Choose your workspace to continue.", "success")
    return redirect(url_for("choose_role"))


@app.route("/choose-role", methods=["GET","POST"])
@login_required
def choose_role():
    if request.method == "POST":
        role = request.form.get("role")
        if role not in ("farmer","buyer"):
            flash("Choose Farmer / Seller or Market Buyer.", "error")
            return redirect(url_for("choose_role"))
        with get_db() as db:
            db.execute("UPDATE users SET role=? WHERE id=?", (role,session["user_id"]))
        return redirect(url_for("dashboard"))
    return render_template("choose_role.html")


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    if not user["role"]:
        return redirect(url_for("choose_role"))
    with get_db() as db:
        if user["role"] == "farmer":
            listings = db.execute("""SELECT * FROM listings WHERE farmer_id=? ORDER BY id DESC""",
                                  (user["id"],)).fetchall()
            offers = db.execute("""SELECT o.*,l.crop,l.district,u.name AS buyer_name
                FROM offers o JOIN listings l ON l.id=o.listing_id
                JOIN users u ON u.id=o.buyer_id
                WHERE l.farmer_id=? ORDER BY o.id DESC""", (user["id"],)).fetchall()
            return render_template("farmer_dashboard.html", listings=listings, offers=offers)
        listings = db.execute("""SELECT l.*,u.name AS farmer_name,u.district AS farmer_district
            FROM listings l JOIN users u ON u.id=l.farmer_id
            WHERE l.status='available' AND l.farmer_id != ? ORDER BY l.id DESC""",
            (user["id"],)).fetchall()
        my_offers = db.execute("""SELECT o.*,l.crop,l.district FROM offers o
            JOIN listings l ON l.id=o.listing_id WHERE o.buyer_id=? ORDER BY o.id DESC""",
            (user["id"],)).fetchall()
        return render_template("buyer_dashboard.html", listings=listings, offers=my_offers)


@app.route("/listing/create", methods=["POST"])
@login_required
def create_listing():
    user = current_user()
    if user["role"] != "farmer":
        flash("Only Farmer / Seller accounts can publish crop listings.", "error")
        return redirect(url_for("dashboard"))
    crop = request.form.get("crop","").strip()
    district = request.form.get("district","").strip()
    try:
        qty = float(request.form.get("quantity_kg","0"))
        price = float(request.form.get("asking_price_kg","0"))
        bulk = float(request.form.get("bulk_price_quintal") or 0)
    except ValueError:
        qty = price = -1
        bulk = 0
    if not crop or not district or qty <= 0 or price <= 0 or bulk < 0:
        flash("Enter a crop, district and valid positive quantity and price.", "error")
        return redirect(url_for("dashboard"))
    with get_db() as db:
        db.execute("""INSERT INTO listings(farmer_id,crop,quantity_kg,asking_price_kg,bulk_price_quintal,
            district,description,created_at) VALUES(?,?,?,?,?,?,?,?)""",
            (user["id"],crop,qty,price,bulk,district,request.form.get("description","").strip(),
             datetime.now().isoformat(timespec="minutes")))
    flash("Your crop listing is now visible to buyers.", "success")
    return redirect(url_for("dashboard"))


@app.route("/offer/create/<int:listing_id>", methods=["POST"])
@login_required
def create_offer(listing_id):
    user = current_user()
    if user["role"] != "buyer":
        flash("Only Market Buyer accounts can send offers.", "error")
        return redirect(url_for("dashboard"))
    try:
        qty = float(request.form.get("quantity_kg","0"))
        price = float(request.form.get("offer_price_kg","0"))
    except ValueError:
        qty = price = 0
    with get_db() as db:
        listing = db.execute("SELECT * FROM listings WHERE id=? AND status='available'",(listing_id,)).fetchone()
        if not listing or listing["farmer_id"] == user["id"]:
            flash("That listing is unavailable.", "error")
        elif qty <= 0 or price <= 0 or qty > listing["quantity_kg"]:
            flash("Check the quantity and offer price. Quantity cannot exceed the available lot.", "error")
        else:
            db.execute("""INSERT INTO offers(listing_id,buyer_id,quantity_kg,offer_price_kg,message,created_at)
                VALUES(?,?,?,?,?,?)""",
                (listing_id,user["id"],qty,price,request.form.get("message","").strip(),
                 datetime.now().isoformat(timespec="minutes")))
            flash("Offer sent. The farmer can accept, reject or discuss it.", "success")
    return redirect(url_for("dashboard"))


@app.route("/offer/<int:offer_id>/<action>", methods=["POST"])
@login_required
def update_offer(offer_id, action):
    if action not in ("accepted","rejected"):
        return redirect(url_for("dashboard"))
    user = current_user()
    with get_db() as db:
        offer = db.execute("""SELECT o.*,l.farmer_id FROM offers o JOIN listings l
            ON l.id=o.listing_id WHERE o.id=?""",(offer_id,)).fetchone()
        if not offer or offer["farmer_id"] != user["id"] or user["role"] != "farmer":
            flash("You cannot update this offer.", "error")
        elif offer["status"] != "pending":
            flash("This offer has already been processed.", "warning")
        else:
            db.execute("UPDATE offers SET status=? WHERE id=?",(action,offer_id))
            if action == "accepted":
                db.execute("UPDATE listings SET status='reserved' WHERE id=?",(offer["listing_id"],))
            flash("Offer " + action + ". Both parties should confirm final delivery and payment terms.", "success")
    return redirect(url_for("dashboard"))


@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user())


@app.route("/switch-role", methods=["POST"])
@login_required
def switch_role():
    role = request.form.get("role")
    if role in ("farmer","buyer"):
        with get_db() as db:
            db.execute("UPDATE users SET role=? WHERE id=?",(role,session["user_id"]))
        flash("Workspace changed.", "success")
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    flash("You have signed out of the demo.", "success")
    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
