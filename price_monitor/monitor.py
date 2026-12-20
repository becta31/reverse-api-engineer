"""Local price history for manually entered or authorized feed data."""
import argparse
import csv
import json
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = ("marketplace", "sku", "name", "region", "seller", "price_type",
          "price_rub", "url", "observed_at")
SCHEMA = """
CREATE TABLE IF NOT EXISTS observations (
    marketplace TEXT NOT NULL, sku TEXT NOT NULL, name TEXT NOT NULL,
    region TEXT NOT NULL, seller TEXT NOT NULL, price_type TEXT NOT NULL,
    price_kopecks INTEGER NOT NULL CHECK(price_kopecks > 0),
    url TEXT NOT NULL, observed_at TEXT NOT NULL,
    PRIMARY KEY (marketplace, sku, region, seller, price_type, observed_at)
);
"""


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.create_function("fold", 1, str.casefold)
    return db


def parse(row):
    values = {key: (row.get(key) or "").strip() for key in FIELDS}
    if not all(values.values()):
        raise ValueError("Все поля обязательны")
    try:
        price = Decimal(values["price_rub"].replace(",", "."))
        kopecks = price * 100
        if not price.is_finite() or kopecks <= 0 or kopecks != kopecks.to_integral_value() or kopecks > 10**12:
            raise ValueError("Некорректная цена")
    except InvalidOperation as exc:
        raise ValueError("Некорректная цена") from exc
    url = urlsplit(values["url"])
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError("Требуется HTTPS URL товара")
    stamp = datetime.fromisoformat(values["observed_at"].replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Дата должна содержать часовой пояс")
    if values["price_type"] not in ("regular", "card", "promotion"):
        raise ValueError("price_type: regular, card или promotion")
    return (values["marketplace"].casefold(), values["sku"], values["name"],
            values["region"].casefold(), values["seller"], values["price_type"],
            int(kopecks), values["url"], stamp.astimezone(timezone.utc).isoformat())


def import_csv(db, filename):
    count = 0
    with open(filename, encoding="utf-8-sig", newline="") as file, db:
        reader = csv.DictReader(file)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("Неверные заголовки CSV")
        for line, row in enumerate(reader, 2):
            try:
                values = parse(row)
                cur = db.execute(
                    "INSERT OR IGNORE INTO observations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", values)
                count += cur.rowcount
            except (ValueError, OverflowError) as exc:
                raise ValueError(f"CSV, строка {line}: {exc}") from exc
    return count


def search(db, query):
    needle = query.casefold()
    return db.execute("""
        SELECT * FROM observations o
        WHERE (instr(fold(name), ?) > 0 OR instr(fold(sku), ?) > 0)
          AND observed_at = (
            SELECT MAX(i.observed_at) FROM observations i
            WHERE i.marketplace=o.marketplace AND i.sku=o.sku AND i.region=o.region
              AND i.seller=o.seller AND i.price_type=o.price_type)
        ORDER BY price_kopecks, marketplace, sku
    """, (needle, needle)).fetchall()


def history(db, marketplace, sku):
    return db.execute("""
        SELECT * FROM observations WHERE marketplace=? AND sku=?
        ORDER BY observed_at DESC, region, seller, price_type
    """, (marketplace.casefold(), sku)).fetchall()


def display(rows):
    for row in rows:
        item = dict(row)
        item["price_rub"] = str(Decimal(item.pop("price_kopecks")) / 100)
        print(json.dumps(item, ensure_ascii=False))
    if not rows:
        print("Нет данных. Импортируйте CSV.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(Path.home() / ".reverse-api" / "prices.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("import").add_argument("csv_file")
    commands.add_parser("search").add_argument("query")
    hist = commands.add_parser("history")
    hist.add_argument("marketplace")
    hist.add_argument("sku")
    args = parser.parse_args()
    path = Path(args.db).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = connect(path)
    try:
        if args.command == "import":
            print(f"Добавлено записей: {import_csv(db, args.csv_file)}")
        elif args.command == "search":
            display(search(db, args.query))
        else:
            display(history(db, args.marketplace, args.sku))
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Ошибка: {exc}\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
