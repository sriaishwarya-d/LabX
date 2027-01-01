import sqlite3
from werkzeug.security import generate_password_hash

def get_db(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db

def init_db(path):
    db = get_db(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE NOT NULL,
      name TEXT NOT NULL,
      role TEXT NOT NULL CHECK(role IN ('student','faculty','technician','admin')),
      password_hash TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS labs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL, code TEXT NOT NULL UNIQUE, capacity INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS pcs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      lab_id INTEGER NOT NULL REFERENCES labs(id),
      pc_code TEXT NOT NULL UNIQUE,
      status TEXT NOT NULL DEFAULT 'available'
    );
    CREATE TABLE IF NOT EXISTS approvals (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      student_id INTEGER NOT NULL REFERENCES users(id),
      lab_id INTEGER NOT NULL REFERENCES labs(id),
      status TEXT NOT NULL DEFAULT 'Pending',
      validity_until TEXT
    );
    CREATE TABLE IF NOT EXISTS sessions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL REFERENCES users(id),
      pc_id INTEGER NOT NULL REFERENCES pcs(id),
      started_at TEXT NOT NULL, ended_at TEXT
    );
    CREATE TABLE IF NOT EXISTS maintenance (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      pc_id INTEGER NOT NULL REFERENCES pcs(id),
      reported_by INTEGER NOT NULL REFERENCES users(id),
      issue TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Waiting',
      created_at TEXT NOT NULL
    );
    """)
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        demo_users = [
          ("admin", "LabX Administrator", "admin", "LabX@2026"),
          ("faculty1", "Demo Faculty", "faculty", "Faculty@123"),
          ("tech1", "Demo Technician", "technician", "Tech@123"),
          ("student1", "Demo Student", "student", "Student@123"),
        ]
        for username, name, role, password in demo_users:
            db.execute("INSERT INTO users(username,name,role,password_hash) VALUES(?,?,?,?)",
                       (username, name, role, generate_password_hash(password)))
    labs = [
      ("AIZORA", "AI", 65, 60),
      ("INTELLINOVA", "IT", 65, 60),
      ("DATA SCIENCE", "DS", 35, 30),
      ("CLOUD", "CL", 35, 30),
    ]
    if db.execute("SELECT COUNT(*) FROM labs").fetchone()[0] == 0:
        for name, code, capacity, regular in labs:
            cur = db.execute("INSERT INTO labs(name,code,capacity) VALUES(?,?,?)", (name,code,capacity))
            lab_id = cur.lastrowid
            for number in range(1, capacity + 1):
                pc_code = f"{code}-{number:02d}"
                db.execute("INSERT INTO pcs(lab_id,pc_code,status) VALUES(?,?,?)",
                           (lab_id, pc_code, "available"))
    db.commit()
    db.close()
