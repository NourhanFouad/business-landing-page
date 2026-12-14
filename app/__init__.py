"""A one-page site for a small business, with the words kept in the database
so the owner can change them without touching the code."""

import os
import sqlite3
from pathlib import Path

from flask import (
    Flask, current_app, flash, g, redirect, render_template, request, session, url_for,
)

DEFAULTS = {
    "business_name": "Nour Bakery",
    "tagline": "Fresh sourdough, baked before sunrise",
    "about": (
        "A small bakery on a quiet street. We bake sourdough, whole wheat and "
        "sweet breads every morning, and we sell coffee while it is still warm."
    ),
    "phone": "+20 100 000 0000",
    "whatsapp": "201000000000",
    "email": "hello@example.test",
    "address": "12 Sample Street, Cairo",
    "hours": "Every day, 7:00 - 21:00",
    "services": (
        "Sourdough loaves|Baked at 5am, out of the oven by 7\n"
        "Whole wheat bread|Stone ground flour, no additives\n"
        "Pastries|Croissants and cinnamon rolls on weekends\n"
        "Coffee|Espresso, flat white, Turkish"
    ),
    "primary_color": "#7b4b2a",
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS content (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    message TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def content():
    db = get_db()
    stored = {row["key"]: row["value"] for row in db.execute("SELECT * FROM content")}
    merged = dict(DEFAULTS)
    merged.update(stored)
    return merged


def services_for(value):
    items = []
    for line in (value or "").splitlines():
        if not line.strip():
            continue
        title, _, description = line.partition("|")
        items.append({"title": title.strip(), "description": description.strip()})
    return items


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "demo-key-not-for-production"),
        DATABASE=os.environ.get("DATABASE", str(Path(app.instance_path) / "site.sqlite")),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", "change-me"),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        get_db().executescript(SCHEMA)
        get_db().commit()

    @app.get("/")
    def landing():
        data = content()
        return render_template(
            "landing.html", site=data, services=services_for(data["services"])
        )

    @app.post("/contact")
    def contact():
        name = request.form.get("name", "").strip()
        message = request.form.get("message", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        if not name or not message:
            flash("A name and a message are enough to reach us.", "error")
            return redirect(url_for("landing") + "#contact")
        db = get_db()
        db.execute(
            "INSERT INTO leads (name, phone, email, message) VALUES (?, ?, ?, ?)",
            (name[:80], phone[:40], email[:120], message[:2000]),
        )
        db.commit()
        flash("Thank you. We will call you back today.", "success")
        return redirect(url_for("landing") + "#contact")

    @app.route("/admin", methods=("GET", "POST"))
    def admin():
        if request.method == "POST" and not session.get("admin"):
            if request.form.get("password", "") == app.config["ADMIN_PASSWORD"]:
                session["admin"] = True
                return redirect(url_for("admin"))
            flash("Wrong password.", "error")
            return render_template("admin_login.html")

        if not session.get("admin"):
            return render_template("admin_login.html")

        db = get_db()
        if request.method == "POST":
            for key in DEFAULTS:
                if key in request.form:
                    db.execute(
                        "INSERT INTO content (key, value) VALUES (?, ?) "
                        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                        (key, request.form.get(key, "")[:2000]),
                    )
            db.commit()
            flash("Saved. The site is updated.", "success")
            return redirect(url_for("admin"))

        leads = db.execute("SELECT * FROM leads ORDER BY id DESC LIMIT 100").fetchall()
        return render_template("admin.html", site=content(), leads=leads)

    @app.post("/admin/logout")
    def logout():
        session.clear()
        return redirect(url_for("landing"))

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5007)
