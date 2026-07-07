from flask import Flask, jsonify, request, send_from_directory
import os, sqlite3
from datetime import datetime

app=Flask(__name__,static_folder=".",static_url_path="")
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
DATABASE=os.path.join(BASE_DIR,"reviews.db")

def db():
    c=sqlite3.connect(DATABASE); c.row_factory=sqlite3.Row; return c

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),message TEXT NOT NULL,created_at TEXT NOT NULL)""")
        c.commit()

@app.route("/")
def home(): return send_from_directory(BASE_DIR,"index.html")

@app.route("/api/reviews",methods=["GET"])
def reviews():
    with db() as c:
        rows=c.execute("SELECT id,name,rating,message,created_at FROM reviews ORDER BY id DESC").fetchall()
        s=c.execute("SELECT COUNT(*) count,COALESCE(AVG(rating),0) average_rating FROM reviews").fetchone()
    return jsonify(reviews=[dict(x) for x in rows],count=s["count"],average_rating=round(s["average_rating"],1))

@app.route("/api/reviews",methods=["POST"])
def add_review():
    d=request.get_json(silent=True) or {}; name=str(d.get("name","")).strip(); message=str(d.get("message","")).strip()
    try: rating=int(d.get("rating",0))
    except: rating=0
    if not name or len(name)>50:return jsonify(error="Please enter a valid name."),400
    if rating not in range(1,6):return jsonify(error="Please select a rating from 1 to 5 stars."),400
    if not message or len(message)>500:return jsonify(error="Please enter a valid review."),400
    with db() as c:
        c.execute("INSERT INTO reviews(name,rating,message,created_at) VALUES(?,?,?,?)",(name,rating,message,datetime.now().strftime("%d %b %Y"))); c.commit()
    return jsonify(message="Review added successfully."),201

init_db()
if __name__=="__main__": app.run(debug=True)
