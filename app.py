import os
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, get_db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("LABX_SECRET_KEY", "change-this-secret-before-deployment")
app.config["DATABASE"] = os.path.join(app.instance_path, "labx.db")
os.makedirs(app.instance_path, exist_ok=True)
init_db(app.config["DATABASE"])

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                flash("You do not have permission to access that page.", "danger")
                return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db(app.config["DATABASE"])
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        db.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db(app.config["DATABASE"])
    labs = db.execute("""
        SELECT l.id, l.name, l.code, l.capacity,
        SUM(CASE WHEN p.status='occupied' THEN 1 ELSE 0 END) AS occupied,
        SUM(CASE WHEN p.status='available' THEN 1 ELSE 0 END) AS available,
        SUM(CASE WHEN p.status='damaged' THEN 1 ELSE 0 END) AS damaged
        FROM labs l LEFT JOIN pcs p ON p.lab_id=l.id GROUP BY l.id ORDER BY l.id
    """).fetchall()
    recent = db.execute("""
        SELECT s.started_at, s.ended_at, u.name AS student, p.pc_code, l.name AS lab
        FROM sessions s JOIN users u ON u.id=s.user_id
        JOIN pcs p ON p.id=s.pc_id JOIN labs l ON l.id=p.lab_id
        ORDER BY s.id DESC LIMIT 8
    """).fetchall()
    db.close()
    return render_template("dashboard.html", labs=labs, recent=recent)

@app.route("/labs")
@login_required
def labs():
    db = get_db(app.config["DATABASE"])
    data = db.execute("""
        SELECT l.*, SUM(CASE WHEN p.status='occupied' THEN 1 ELSE 0 END) occupied,
        SUM(CASE WHEN p.status='available' THEN 1 ELSE 0 END) available,
        SUM(CASE WHEN p.status='damaged' THEN 1 ELSE 0 END) damaged
        FROM labs l LEFT JOIN pcs p ON p.lab_id=l.id GROUP BY l.id
    """).fetchall()
    db.close()
    return render_template("labs.html", labs=data)

@app.route("/lab/<int:lab_id>")
@login_required
def lab_detail(lab_id):
    db = get_db(app.config["DATABASE"])
    lab = db.execute("SELECT * FROM labs WHERE id=?", (lab_id,)).fetchone()
    pcs = db.execute("SELECT * FROM pcs WHERE lab_id=? ORDER BY pc_code", (lab_id,)).fetchall()
    db.close()
    if not lab:
        flash("Lab not found.", "danger")
        return redirect(url_for("labs"))
    return render_template("lab_detail.html", lab=lab, pcs=pcs)

@app.route("/maintenance", methods=["GET", "POST"])
@login_required
def maintenance():
    db = get_db(app.config["DATABASE"])
    if request.method == "POST":
        pc_id = request.form.get("pc_id", type=int)
        issue = request.form.get("issue", "").strip()
        if pc_id and issue:
            db.execute("INSERT INTO maintenance(pc_id, reported_by, issue, status, created_at) VALUES(?,?,?,?,?)",
                       (pc_id, session["user_id"], issue, "Waiting", datetime.now().isoformat(timespec="minutes")))
            db.commit()
            flash("Maintenance request submitted.", "success")
        else:
            flash("Choose a PC and describe the issue.", "warning")
    reports = db.execute("""
        SELECT m.*, p.pc_code, l.name lab_name, u.name reporter
        FROM maintenance m JOIN pcs p ON p.id=m.pc_id JOIN labs l ON l.id=p.lab_id
        JOIN users u ON u.id=m.reported_by ORDER BY m.id DESC
    """).fetchall()
    pcs = db.execute("SELECT p.id,p.pc_code,l.name lab_name FROM pcs p JOIN labs l ON l.id=p.lab_id ORDER BY l.id,p.pc_code").fetchall()
    db.close()
    return render_template("maintenance.html", reports=reports, pcs=pcs)

@app.route("/maintenance/<int:report_id>/status", methods=["POST"])
@login_required
@role_required("technician", "admin")
def update_maintenance(report_id):
    status = request.form.get("status")
    if status not in ("Waiting", "Accepted", "Done"):
        flash("Invalid status.", "danger")
        return redirect(url_for("maintenance"))
    db = get_db(app.config["DATABASE"])
    db.execute("UPDATE maintenance SET status=? WHERE id=?", (status, report_id))
    db.commit()
    db.close()
    flash("Maintenance status updated.", "success")
    return redirect(url_for("maintenance"))

@app.route("/approvals")
@login_required
@role_required("faculty", "admin")
def approvals():
    db = get_db(app.config["DATABASE"])
    rows = db.execute("""
        SELECT a.*, u.name student_name, u.username, l.name lab_name
        FROM approvals a JOIN users u ON u.id=a.student_id JOIN labs l ON l.id=a.lab_id
        ORDER BY a.id DESC
    """).fetchall()
    db.close()
    return render_template("approvals.html", approvals=rows)

@app.route("/approvals/<int:approval_id>", methods=["POST"])
@login_required
@role_required("faculty", "admin")
def update_approval(approval_id):
    status = request.form.get("status")
    if status not in ("Approved", "Rejected", "Pending"):
        return redirect(url_for("approvals"))
    db = get_db(app.config["DATABASE"])
    db.execute("UPDATE approvals SET status=? WHERE id=?", (status, approval_id))
    db.commit()
    db.close()
    flash("Approval updated.", "success")
    return redirect(url_for("approvals"))

@app.route("/api/pc/<int:pc_id>/status", methods=["POST"])
@login_required
@role_required("technician", "admin")
def pc_status(pc_id):
    status = request.json.get("status", "")
    if status not in ("available", "damaged", "occupied"):
        return jsonify({"error": "Invalid status"}), 400
    db = get_db(app.config["DATABASE"])
    db.execute("UPDATE pcs SET status=? WHERE id=?", (status, pc_id))
    db.commit()
    db.close()
    return jsonify({"message": "PC status updated", "status": status})

if __name__ == "__main__":
    app.run(debug=True)
