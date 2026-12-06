# db_handler.py
#
# This is a MOCK database module.
# In a real application, this file would import your database
# library (like sqlite3, psycopg2, or an ORM like SQLAlchemy)
# and execute actual queries to fetch live data.

import random

def get_overview_data():
    """Simulates fetching the 4 main overview cards."""
    # In a real app:
    # "SELECT COUNT(*) FROM products"
    # "SELECT SUM(stock_quantity) FROM products"
    # "SELECT COUNT(*) FROM products WHERE stock_quantity < 10"
    # "SELECT COUNT(*) FROM products WHERE stock_quantity = 0"
    print("DB: Fetching overview data...")
    return {
        "total_products": random.randint(900, 1500),
        "total_stocks": random.randint(4500, 6000),
        "running_low": random.randint(10, 30),
        "out_of_stock": random.randint(5, 20),
    }

def get_inventory_values():
    """Simulates fetching sold vs. remaining stock."""
    # In a real app:
    # "SELECT SUM(sold_units), SUM(remaining_units) FROM inventory_summary"
    print("DB: Fetching inventory values...")
    sold = random.randint(2000, 4000)
    remaining = random.randint(500, 1500)
    return {
        "sold": sold,
        "remaining": remaining,
    }

def get_inventory_health():
    """Simulates fetching stock levels for all products."""
    # In a real app:
    # "SELECT name, stock_percentage FROM products ORDER BY stock_percentage ASC"
    print("DB: Fetching inventory health...")
    items = [
        ("Hammer", random.randint(5, 15)),
        ("Screwdriver Set", random.randint(10, 25)),
        ("Electric Drill", random.randint(15, 30)),
        ("Adjustable Wrench", random.randint(30, 50)),
        ("Measuring Tape", random.randint(40, 60)),
        ("Pliers", random.randint(50, 70)),
        ("Handsaw", random.randint(70, 85)),
        ("Paint Brush", random.randint(80, 95)),
        ("Nails (Assorted)", random.randint(90, 100)),
        ("Sandpaper Sheets", random.randint(90, 100)),
        ("Red Paint", random.randint(90, 100)),
        ("White Paint", random.randint(90, 100)),
    ]
    random.shuffle(items)
    return items

def get_top_selling_products():
    """Simulates fetching the top 5 most sold products."""
    # In a real app:
    # "SELECT name FROM products ORDER BY sales_count DESC LIMIT 5"
    print("DB: Fetching top 5 products...")
    products = [
        "Hammer", "Screwdriver Set", "W-Paint", "Paint Brush",
        "Nails (Assorted)", "Sandpaper Sheets"
    ]
    random.shuffle(products)
    # Format them with numbers
    top_5 = [f"{i+1}. {name}" for i, name in enumerate(products[:5])]
    return top_5