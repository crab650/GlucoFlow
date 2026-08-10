import sqlite3
from pathlib import Path

from flask import current_app, g


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    display_name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    glucose_unit TEXT NOT NULL DEFAULT 'mmol/L',
    input_glucose_unit TEXT NOT NULL DEFAULT 'mmol/L',
    display_glucose_unit TEXT NOT NULL DEFAULT 'mmol/L',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS daily_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    record_date TEXT NOT NULL,
    fasting_glucose REAL,
    breakfast_time TEXT,
    breakfast_food TEXT,
    breakfast_glucose REAL,
    lunch_time TEXT,
    lunch_food TEXT,
    lunch_glucose REAL,
    dinner_time TEXT,
    dinner_food TEXT,
    dinner_glucose REAL,
    notes TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, record_date),
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def init_db() -> None:
    database_path = Path(current_app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)
    db = get_db()
    db.executescript(SCHEMA)
    user_columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
    if "glucose_unit" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN glucose_unit TEXT NOT NULL DEFAULT 'mmol/L'")
    if "input_glucose_unit" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN input_glucose_unit TEXT NOT NULL DEFAULT 'mmol/L'")
        db.execute("UPDATE users SET input_glucose_unit = glucose_unit")
    if "display_glucose_unit" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN display_glucose_unit TEXT NOT NULL DEFAULT 'mmol/L'")
        db.execute("UPDATE users SET display_glucose_unit = glucose_unit")
    db.commit()


def register_database(app) -> None:
    @app.teardown_appcontext
    def close_db(_error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()
