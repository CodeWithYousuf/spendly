import sqlite3
import os
from werkzeug.security import generate_password_hash


def get_db():
    conn = sqlite3.connect(os.path.join(os.path.dirname(__file__), '..', 'expense_tracker.db'))
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            )
        ''')
        conn.commit()
    finally:
        conn.close()


def seed_db():
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM users')
        if cursor.fetchone()[0] > 0:
            return

        demo_password = generate_password_hash('demo123')
        cursor.execute(
            'INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)',
            ('Demo User', 'demo@spendly.com', demo_password)
        )
        user_id = cursor.lastrowid

        expenses = [
            (user_id, 12.50, 'Food', '2026-04-01', 'Lunch at campus cafe'),
            (user_id, 45.00, 'Bills', '2026-04-03', 'Internet bill'),
            (user_id, 8.00, 'Transport', '2026-04-05', 'Bus pass'),
            (user_id, 30.00, 'Entertainment', '2026-04-08', 'Movie tickets'),
            (user_id, 22.75, 'Food', '2026-04-12', 'Grocery run'),
            (user_id, 15.00, 'Health', '2026-04-15', 'Pharmacy'),
            (user_id, 60.00, 'Shopping', '2026-04-18', 'New headphones'),
            (user_id, 5.50, 'Other', '2026-04-22', 'Miscellaneous'),
        ]

        cursor.executemany(
            'INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)',
            expenses
        )
        conn.commit()
    finally:
        conn.close()
