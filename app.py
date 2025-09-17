from flask import Flask, jsonify, render_template, request, redirect, url_for
import json
import os
from threading import Lock

app = Flask(__name__)
DATA_FILE = 'articles.json'
file_lock = Lock()

def load_articles():
    if not os.path.exists(DATA_FILE):
        return []  # Return empty list if file doesn’t exist
    with file_lock, open(DATA_FILE, "r") as f:
        return json.load(f)

def save_articles(articles):
    with file_lock, open(DATA_FILE, "w") as f:
        json.dump(articles, f, indent=4)

@app.route("/api/articles")
def api_articles():
    return jsonify(load_articles())

@app.route("/")
def home():
    articles = load_articles()
    return render_template("index.html", articles=articles)

@app.route("/add", methods=["GET", "POST"])
def add_article():
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        articles = load_articles()
        new_article = {
            "id": max([a["id"] for a in articles], default=0) + 1,
            "title": title,
            "content": content
        }
        articles.append(new_article)
        save_articles(articles)

        return redirect(url_for("home"))
    return render_template("add.html")

@app.route("/delete/<int:article_id>", methods=["POST"])
def delete_article(article_id):
    articles = load_articles()
    articles = [a for a in articles if a["id"] != article_id]

    # Reassign IDs for consistency
    for i, article in enumerate(articles, start=1):
        article["id"] = i

    save_articles(articles)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
