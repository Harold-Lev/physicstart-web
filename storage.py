"""Persistent, private server storage. Each learner has a separate progress database."""
import os
import sqlite3
from pathlib import Path


def data_dir():
    root = Path(os.environ.get("PHYSICSTART_DATA", Path.home() / "physicstart-data"))
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    return root


def accounts():
    db = sqlite3.connect(data_dir() / "accounts.sqlite3", timeout=10)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, salt BLOB, digest BLOB);
        CREATE TABLE IF NOT EXISTS sessions (
          hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, csrf TEXT, expires INTEGER);
        CREATE TABLE IF NOT EXISTS limits (
          bucket TEXT PRIMARY KEY, attempts INTEGER, expires INTEGER);
    """)
    return db


def progress(user_id):
    db = sqlite3.connect(data_dir() / f"student-{int(user_id)}.sqlite3", timeout=10)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS log (
          id INTEGER PRIMARY KEY, b INTEGER, i INTEGER, seed INTEGER,
          token TEXT UNIQUE, ok INTEGER, reply TEXT);
        CREATE TABLE IF NOT EXISTS chat (q TEXT, a TEXT);
    """)
    return db
