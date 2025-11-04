from flask import Flask, render_template, request, redirect, url_for, session
import json, os
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "secret123"

DATA_FILE = "data/users.json"

# -------------------- Helper Functions --------------------
def load_users():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"users": []}

def save_users(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Calculate average cycle and period length
def calculate_cycle_stats(periods):
    if len(periods) < 2:
        return None, None
    cycle_lengths = []
    for i in range(1, len(periods)):
        start_prev = datetime.strptime(periods[i-1]["start_date"], "%Y-%m-%d")
        start_curr = datetime.strptime(periods[i]["start_date"], "%Y-%m-%d")
        cycle_lengths.append((start_curr - start_prev).days)
    avg_cycle = sum(cycle_lengths) // len(cycle_lengths)

    period_lengths = []
    for p in periods:
        start = datetime.strptime(p["start_date"], "%Y-%m-%d")
        end = datetime.strptime(p["end_date"], "%Y-%m-%d")
        period_lengths.append((end - start).days + 1)
    avg_period = sum(period_lengths) // len(period_lengths)

    return avg_cycle, avg_period

# Check upcoming period notification
def check_upcoming_period(periods):
    if not periods:
        return None
    today = datetime.today().date()
    last_period = periods[-1]
    last_start = datetime.strptime(last_period["start_date"], "%Y-%m-%d").date()
    next_period = last_start + timedelta(days=28)
    days_left = (next_period - today).days
    if 0 <= days_left <= 3:
        return f"Your period may start in {days_left} day(s) 🚺"
    return None

# -------------------- Routes --------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        users = load_users()["users"]

        for user in users:
            if user["email"] == email and user["password"] == password:
                session["user"] = email
                return redirect(url_for("dashboard"))
        return "Invalid login! Try again."
    return render_template("login.html")

@app.route("/register", methods=["POST"])
def register():
    email = request.form["email"]
    password = request.form["password"]

    data = load_users()

    for user in data["users"]:
        if user["email"] == email:
            return "User already exists!"

    data["users"].append({"email": email, "password": password, "periods": []})
    save_users(data)
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    data = load_users()
    user = next((u for u in data["users"] if u["email"] == session["user"]), None)

    next_period = ovulation = fertile_window = None
    if user and user["periods"]:
        last_period = user["periods"][-1]
        last_start = datetime.strptime(last_period["start_date"], "%Y-%m-%d")
        cycle_length = 28
        next_period = last_start + timedelta(days=cycle_length)
        ovulation = next_period - timedelta(days=14)
        fertile_window = (ovulation - timedelta(days=5), ovulation + timedelta(days=1))

    avg_cycle, avg_period = calculate_cycle_stats(user["periods"]) if user and user["periods"] else (None, None)
    notification = check_upcoming_period(user["periods"]) if user and user["periods"] else None

    #prepare charts data for moods & flow
    mood_counts = {"Happy":0, "Netural":0, "Irritated":0}
    flow_counts = {"Light":0, "Medium":0, "Heavy":0}

    for p in user["periods"]:
        mood_counts[p["mood"]] = mood_counts.get(p["mood"],0)+1
        flow_counts[p["flow"]] = flow_counts.get(p["flow"],0) +1

    return render_template("index.html",
                           user=session["user"],
                           periods=user["periods"] if user else [],
                           next_period=next_period,
                           ovulation=ovulation,
                           fertile_window=fertile_window,
                           avg_cycle=avg_cycle,
                           avg_period=avg_period,
                           notification=notification,
                           mood_counts=mood_counts,
                           flow_counts=flow_counts,
                           period_days=[(datetime.strptime(p["start_date"], "%Y-%m-%d").date(), datetime.strptime(p["end_date"], "%Y-%m-%d").date()) for p in user["periods"]],
                           )

@app.route("/add_period", methods=["GET", "POST"])
def add_period():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]
        flow = request.form["flow"]
        mood = request.form["mood"]

        data = load_users()
        for user in data["users"]:
            if user["email"] == session["user"]:
                user["periods"].append({
                    "start_date": start_date,
                    "end_date": end_date,
                    "flow": flow,
                    "mood": mood
                })
                break
        save_users(data)
        return redirect(url_for("dashboard"))

    return render_template("add_period.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# -------------------- Main --------------------
if __name__ == "__main__":
    app.run(debug=True)
