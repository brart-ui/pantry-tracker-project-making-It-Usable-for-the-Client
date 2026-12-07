"""Pantry Tracker: CSV inventory, questions, and a package shopping plan."""

import csv
from datetime import date
from pathlib import Path
import re

DATA_FILE = Path(__file__).with_name("pantry.csv")
FIELDS = ("item", "category", "quantity", "low_stock_level", "best_by_date", "unit")
LOW_QUESTIONS = {"what is low", "what's low", "which items are low", "what items are low", "low stock"}
HELP = "I can answer how much of an item is on hand or what is low. Try: how many cans of corn do we have?"


def load_data(filename):
    """Read an editable inventory; return [] and explain invalid or missing files."""
    try:
        with open(filename, newline="", encoding="utf-8-sig") as source:
            reader = csv.DictReader(source, strict=True)
            if reader.fieldnames is None or tuple(reader.fieldnames) != FIELDS:
                raise ValueError("header must be: " + ", ".join(FIELDS))
            products = []
            for number, row in enumerate(reader, start=2):
                if None in row or any(row.get(key) is None for key in FIELDS):
                    raise ValueError(f"row {number} has the wrong number of columns")
                row = {key: value.strip() for key, value in row.items()}
                if not all(row.values()):
                    raise ValueError(f"row {number} has a blank field")
                for field in ("quantity", "low_stock_level"):
                    row[field] = int(row[field])
                    if row[field] < 0:
                        raise ValueError(f"row {number} has a negative {field}")
                if date.fromisoformat(row["best_by_date"]).isoformat() != row["best_by_date"]:
                    raise ValueError(f"row {number} has an invalid date format")
                products.append(row)
            return products
    except (OSError, UnicodeError, csv.Error, ValueError, TypeError) as error:
        print(f"Could not load pantry data from {filename}: {error}. Check the CSV file and try again.")
        return []


def normalize(text):
    return " ".join(re.sub(r"[^\w\s']", " ", text.lower()).split())


def singular(word):
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("es") and word[:-2].endswith(("s", "x", "ch", "sh")):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us")) and len(word) > 3:
        return word[:-1]
    return word


def item_words(item):
    return [singular(w) for w in normalize(item).split() if w != "canned"]


def find_item(query, products):
    """Match exact names first, then whole words and prefixes (e.g. 'pea' or 'rice')."""
    phrase = normalize(query)
    if not phrase:
        return []
    exact = [p for p in products if normalize(p["item"]) == phrase]
    if exact:
        return exact
    ignored = {"how", "many", "much", "of", "do", "we", "have", "on", "hand", "is", "the",
               "any", "are", "there", "in", "pantry", "our", "can", "cans", "bag", "bags",
               "box", "boxes", "jar", "jars", "bottle", "bottles", "container", "containers", "canned"}
    words = [singular(w) for w in phrase.split() if w not in ignored]
    if not words:
        return []
    return [p for p in products if all(any(name.startswith(word) for name in item_words(p["item"])) for word in words)]


def get_low_stock(products):
    return [p for p in products if p["quantity"] <= p["low_stock_level"]]


def show_results(matches, low_stock=False):
    if not matches:
        print("Nothing is low." if low_stock else "No matching item found. " + HELP)
        return
    if low_stock:
        print("Low stock (on hand is at or below the low-stock level):")
    elif len(matches) > 1:
        print("Multiple items match. Quantities are shown separately:")
    for p in matches:
        status = "OUT OF STOCK" if p["quantity"] == 0 else "LOW STOCK" if p["quantity"] <= p["low_stock_level"] else "In stock"
        print(f"{p['item']}\n  On hand: {p['quantity']} {p['unit']}\n  Category: {p['category']}"
              f"\n  Low-stock level: {p['low_stock_level']} {p['unit']}\n  Best by: {p['best_by_date']}"
              f"\n  Status: {status}\n")


def answer_question(text, products=None):
    """Print the answer to a supported plain-language question."""
    if products is None:
        products = load_data(DATA_FILE)
    question = normalize(text)
    if question in LOW_QUESTIONS:
        show_results(get_low_stock(products), low_stock=True)
    elif question.startswith(("how many ", "how much ", "do we have ", "is there any ")):
        matches = find_item(question, products)
        if matches:
            show_results(matches)
        else:
            print(HELP)
    else:
        print(HELP)


def positive_number(prompt):
    """Keep asking until a whole number greater than zero is entered."""
    while True:
        try:
            value = int(input(prompt).strip())
            if value > 0:
                return value
        except ValueError:
            pass
        print("Please enter a whole number greater than 0 (for example, 2).")


def shopping_plan(products):
    print("Plan unopened packages needed for a number of days.")
    name = input("Item (for example, Canned Corn): ")
    matches = find_item(name, products)
    if not matches:
        print("No matching item found. Try a name such as Canned Corn or Rice.")
        return
    if len(matches) > 1:
        print("Several items match:")
        for index, product in enumerate(matches, 1):
            print(f"  {index}. {product['item']}")
        selection = positive_number("Choose an item number: ")
        while selection > len(matches):
            print("Choose one of the listed item numbers.")
            selection = positive_number("Choose an item number: ")
        product = matches[selection - 1]
    else:
        product = matches[0]
    per_day = positive_number(f"How many {product['unit']} of {product['item']} do you need per day? ")
    days = positive_number("How many days are you planning for? ")
    needed = per_day * days
    shortage = max(needed - product["quantity"], 0)
    day_label = "day" if days == 1 else "days"
    print(f"{product['item']}: need {needed} {product['unit']} for {days} {day_label}; "
          f"{product['quantity']} on hand; buy {shortage} {product['unit']}.")


def main():
    products = load_data(DATA_FILE)
    if not products:
        print("No usable pantry items were loaded. Add rows to pantry.csv and restart.")
        return
    while True:
        print("\nHousehold Pantry Tracker — fictional sample pantry")
        print("1. Find an item\n2. Ask a question\n3. Plan shopping\n4. Quit")
        try:
            choice = input("Choose 1–4: ").strip()
            if choice == "1":
                show_results(find_item(input("Item name: "), products))
            elif choice == "2":
                answer_question(input("Ask a question: "), products)
            elif choice == "3":
                shopping_plan(products)
            elif choice == "4":
                print("Goodbye!")
                return
            else:
                print("Please choose 1, 2, 3, or 4.")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return


if __name__ == "__main__":
    main()
