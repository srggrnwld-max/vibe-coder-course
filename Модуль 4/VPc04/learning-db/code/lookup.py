"""Поиск по артикулу в SQLite с передачей значения отдельным параметром."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("database", type=Path)
parser.add_argument("sku")
args = parser.parse_args()

with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
    rows = connection.execute(
        "SELECT sku, name, price FROM products WHERE sku = ?",
        (args.sku,),
    ).fetchall()

for row in rows:
    print(*row, sep=" | ")
if not rows:
    print("Товар не найден.")
