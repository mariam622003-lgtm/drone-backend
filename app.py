# ---------- Imports & App Setup ----------
from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------- Database Connection ----------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------- Login Endpoint ----------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    admin_id = data.get("admin_id")
    password = data.get("password")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM admin WHERE admin_id = ? AND password = ?",
        (admin_id, password)
    )
    user = cursor.fetchone()
    conn.close()

    if user:
        return jsonify({"success": True, "message": "Login successful"})
    else:
        return jsonify({"success": False, "message": "Invalid ID or Password"}), 401

# ---------- Initialize Database ----------
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id TEXT,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

# ---------- Insert Default Admin ----------
def insert_default_admin():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO admin (admin_id, password)
        SELECT ?, ?
        WHERE NOT EXISTS (
            SELECT 1 FROM admin WHERE admin_id = ?
        )
    """, ("1234", "Abc12345", "1234"))
    conn.commit()
    conn.close()

# ---------- Run Application ----------
if __name__ == "__main__":
    init_db()
    insert_default_admin()
    app.run(debug=True, host="0.0.0.0", port=5000)