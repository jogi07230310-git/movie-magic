import os, sqlite3, uuid
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from aws_services import publish_booking_notification

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")
DB_PATH = os.getenv("SQLITE_PATH", "movie_magic.db")

MOVIES = [
    {"id":"pushpa2","title":"Pushpa 2: The Rule","language":"Telugu","genre":"Action / Drama","year":2024,"status":"Now Showing","description":"The story continues with Pushpa facing new challenges and rivals.","poster":"https://image.tmdb.org/t/p/w500/1A1aC4G8xQ8x1Vx5x8x0x0x0x0.jpg"},
    {"id":"kalki2898","title":"Kalki 2898 AD","language":"Telugu","genre":"Sci-Fi / Action","year":2024,"status":"Now Showing","description":"A futuristic story inspired by Indian mythology.","poster":"https://image.tmdb.org/t/p/w500/2.jpg"},
    {"id":"salaar","title":"Salaar: Part 1 – Ceasefire","language":"Telugu","genre":"Action","year":2023,"status":"Now Showing","description":"Two friends, a promise, and a powerful kingdom.","poster":"https://image.tmdb.org/t/p/w500/3.jpg"},
    {"id":"rrr","title":"RRR","language":"Telugu","genre":"Action / Drama","year":2022,"status":"Now Showing","description":"An epic tale of friendship and courage.","poster":"https://image.tmdb.org/t/p/w500/4.jpg"},
    {"id":"devara","title":"Devara: Part 1","language":"Telugu","genre":"Action / Drama","year":2024,"status":"Now Showing","description":"A coastal action drama.","poster":"https://image.tmdb.org/t/p/w500/5.jpg"},
    {"id":"avengers-doomsday","title":"Avengers: Doomsday","language":"English","genre":"Action / Sci-Fi","year":2026,"status":"Upcoming","description":"An upcoming Marvel Studios film. Release and booking details will be updated when officially confirmed.","poster":"https://image.tmdb.org/t/p/w500/6.jpg"},
    {"id":"avatar-fire-ash","title":"Avatar: Fire and Ash","language":"English","genre":"Sci-Fi / Adventure","year":2025,"status":"Now Showing","description":"A new journey in the world of Pandora.","poster":"https://image.tmdb.org/t/p/w500/7.jpg"},
    {"id":"superman","title":"Superman","language":"English","genre":"Action / Adventure","year":2025,"status":"Now Showing","description":"A new chapter for the legendary superhero.","poster":"https://image.tmdb.org/t/p/w500/8.jpg"},
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS bookings(
          id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, movie_id TEXT NOT NULL,
          movie_title TEXT NOT NULL, city TEXT NOT NULL, theatre TEXT NOT NULL,
          show_date TEXT NOT NULL, show_time TEXT NOT NULL, seats TEXT NOT NULL,
          total REAL NOT NULL, created_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id));
        """)

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"error":"Please log in before booking."}), 401
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return render_template("index.html", movies=MOVIES, user=session.get("user_name"))

@app.route("/api/movies")
def get_movies():
    q = request.args.get("q","").lower()
    lang = request.args.get("language","")
    data = [m for m in MOVIES if q in (m["title"]+" "+m["genre"]).lower()
            and (not lang or m["language"] == lang)]
    return jsonify(data)

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    name, email, password = data.get("name","").strip(), data.get("email","").strip().lower(), data.get("password","")
    if not name or not email or len(password) < 8:
        return jsonify({"error":"Enter your name, a valid email, and a password of at least 8 characters."}), 400
    try:
        with db() as con:
            cur = con.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                              (name,email,generate_password_hash(password)))
            session["user_id"], session["user_name"] = cur.lastrowid, name
        return jsonify({"message":"Account created. You are logged in."})
    except sqlite3.IntegrityError:
        return jsonify({"error":"An account with that email already exists."}), 409

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    with db() as con:
        user = con.execute("SELECT * FROM users WHERE email=?", (data.get("email","").lower(),)).fetchone()
    if not user or not check_password_hash(user["password_hash"], data.get("password","")):
        return jsonify({"error":"Incorrect email or password."}), 401
    session["user_id"], session["user_name"] = user["id"], user["name"]
    return jsonify({"message":f"Welcome, {user['name']}."})

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/api/bookings", methods=["POST"])
@login_required
def create_booking():
    data = request.get_json() or {}
    required = ["movie_id","city","theatre","date","time","seats"]
    if any(not data.get(k) for k in required):
        return jsonify({"error":"Please complete every booking field."}), 400
    movie = next((m for m in MOVIES if m["id"] == data["movie_id"]), None)
    if not movie:
        return jsonify({"error":"Movie not found."}), 404
    if movie["status"] == "Upcoming":
        return jsonify({"error":"Tickets are not available for this upcoming movie yet."}), 400
    seats = data["seats"]
    if not isinstance(seats, list) or not 1 <= len(seats) <= 8:
        return jsonify({"error":"Select between 1 and 8 seats."}), 400
    booking_id = "MM-" + uuid.uuid4().hex[:10].upper()
    total = len(seats) * 180
    # Demo booking storage. For production, replace with DynamoDB conditional transactions.
    with db() as con:
        con.execute("""INSERT INTO bookings
        (id,user_id,movie_id,movie_title,city,theatre,show_date,show_time,seats,total,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (booking_id,session["user_id"],movie["id"],movie["title"],data["city"],
         data["theatre"],data["date"],data["time"],",".join(seats),total,datetime.utcnow().isoformat()))
    notification = publish_booking_notification({
        "booking_id":booking_id, "movie":movie["title"], "city":data["city"],
        "theatre":data["theatre"], "date":data["date"], "time":data["time"],
        "seats":", ".join(seats), "total":total
    })
    return jsonify({"message":"Demo booking created.","booking_id":booking_id,
                    "total":total,"notification":notification}), 201

@app.route("/api/my-bookings")
@login_required
def my_bookings():
    with db() as con:
        rows = con.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY created_at DESC",
                           (session["user_id"],)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/health")
def health():
    return jsonify({"status":"ok","app":"Movie Magic"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT",5000)), debug=os.getenv("FLASK_DEBUG","false").lower()=="true")
