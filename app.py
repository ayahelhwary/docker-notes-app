import os, logging
from flask import Flask, request, jsonify, render_template_string, redirect, url_for
import mysql.connector
from mysql.connector import pooling, Error

app = Flask(__name__)

app.config.update(
    DB_HOST=os.getenv("DB_HOST", "db"),
    DB_PORT=int(os.getenv("DB_PORT", "3306")),
    DB_NAME=os.getenv("DB_NAME", "notesdb"),
    DB_USER=os.getenv("DB_USER", "notes"),
    DB_PASSWORD=os.getenv("DB_PASSWORD", "change-me-notes"),
)

# ==============================
# Connection Pool
# ==============================
_pool = None

def init_pool():
    global _pool
    if not _pool:
        _pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="notes_pool",
            pool_size=5,
            host=app.config['DB_HOST'],
            port=app.config['DB_PORT'],
            database=app.config['DB_NAME'],
            user=app.config['DB_USER'],
            password=app.config['DB_PASSWORD']
        )

def get_conn():
    if not _pool:
        init_pool()
    return _pool.get_connection()

# ==============================
# DB Schema Creation
# ==============================
def ensure_schema():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    except Error as e:
        logging.error(f"DB schema creation failed: {e}")

def check_ready():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchall()  # ✅ تأكد من قراءة كل النتائج
        cur.close()
        conn.close()
        return True, "ok"
    except Exception as e:
        return False, str(e)


# ==============================
# HTML Template
# ==============================
INDEX_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Notes App</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f4f4;
            max-width: 700px;
            margin: 40px auto;
            padding: 20px;
            background-color: white;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        h2 {
            text-align: center;
            margin-bottom: 20px;
        }
        form {
            text-align: center;
        }
        textarea {
            width: 100%;
            padding: 10px;
            font-size: 16px;
            border-radius: 6px;
            border: 1px solid #ccc;
            resize: vertical;
        }
        input[type="submit"], .delete-btn {
            margin-top: 10px;
            padding: 8px 15px;
            font-size: 14px;
            border-radius: 6px;
            border: none;
            cursor: pointer;
        }
        input[type="submit"] {
            background-color: #007bff;
            color: white;
        }
        input[type="submit"]:hover {
            background-color: #0056b3;
        }
        .delete-btn {
            background-color: #dc3545;
            color: white;
        }
        .delete-btn:hover {
            background-color: #a71d2a;
        }
        .note {
            border-bottom: 1px solid #ddd;
            padding: 10px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .note-content {
            flex-grow: 1;
        }
        .note time {
            color: #888;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <h2>📝 Write your note</h2>
    <form method="POST">
        <textarea name="note" rows="4" placeholder="Write your note here..."></textarea><br>
        <input type="submit" value="Save Note">
    </form>

    <hr>

    <h3>📚 Previous Notes</h3>
    {% for note in notes %}
        <div class="note">
            <div class="note-content">
                <time>🕒 {{note['created_at']}}</time><br>
                📌 {{note['content']}}
            </div>
            <form method="POST" action="/delete/{{note['id']}}" style="display:inline;">
                <button type="submit" class="delete-btn">Delete</button>
            </form>
        </div>
    {% endfor %}
</body>
</html>
'''

# ==============================
# Routes
# ==============================
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        content = request.form.get("note", "").strip()
        if content:
            try:
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("INSERT INTO notes (content) VALUES (%s)", (content,))
                conn.commit()
                conn.close()
            except Error as e:
                logging.error(f"Insert failed: {e}")
        return redirect(url_for("index"))

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM notes ORDER BY created_at DESC")
    notes = cur.fetchall()
    conn.close()
    return render_template_string(INDEX_HTML, notes=notes)

@app.route("/notes", methods=["GET", "POST"])
def notes_api():
    if request.method == "POST":
        data = request.get_json()
        content = data.get("content", "").strip()
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("INSERT INTO notes (content) VALUES (%s)", (content,))
            conn.commit()
            note_id = cur.lastrowid
            conn.close()
            return jsonify({"id": note_id, "content": content}), 201
        except Error as e:
            return jsonify({"error": str(e)}), 500

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM notes ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return jsonify(rows)

@app.route("/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM notes WHERE id=%s", (note_id,))
        conn.commit()
        conn.close()
    except Error as e:
        logging.error(f"Delete failed: {e}")
    return redirect(url_for("index"))

@app.route("/healthz")
def healthz():
    ok, detail = check_ready()
    return ({"status": "ok" if ok else "unhealthy", "detail": detail}, 200 if ok else 503)

# ==============================
# Run
# ==============================
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ensure_schema()
    app.run(host="0.0.0.0", port=5000)

