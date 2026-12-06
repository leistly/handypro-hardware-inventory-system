import mysql.connector
import hashlib
from datetime import date, timedelta # Ensure datetime is imported

# --- DATABASE CONFIGURATION ---
# ⚠️ IMPORTANT: Fill in your MySQL root password here!
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '062703',  # <-- PUT YOUR MYSQL ROOT PASSWORD HERE
    'database': 'handypro_inventory'
}

def get_db_connection():
    """Establishes and returns a database connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        if err.errno == 1045:
            print("DATABASE ERROR: Access denied. Check 'user'/'password' in DB_CONFIG.")
        elif err.errno == 1049:
            print(f"DATABASE ERROR: Database '{DB_CONFIG['database']}' does not exist.")
        elif err.errno == 2003:
             print(f"DATABASE ERROR: Can't connect to MySQL server on '{DB_CONFIG['host']}'. Is XAMPP running?")
        else:
            print(f"Error connecting to database: {err}")
        return None

def check_login(email, password):
    """Checks user credentials against the database."""
    conn = get_db_connection()
    if not conn: return False
    cursor = conn.cursor(dictionary=True)
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    # Ensure role is checked if necessary, or remove 'AND role = admin' if not needed
    query = ("SELECT user_id FROM users WHERE email = %s AND password_hash = %s AND role = 'admin'")
    user = None
    try:
        cursor.execute(query, (email, password_hash))
        user = cursor.fetchone()
    except mysql.connector.Error as err:
        print(f"Database query error (check_login): {err}")
    finally:
        # Check if conn exists before closing cursor/connection
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

    if user:
        print("Login successful!")
        return True
    else:
        print("Invalid email, password, or role.")
        return False

# --- DASHBOARD FUNCTIONS ---

def get_dashboard_overview(start_date, end_date):
    """Fetches overview cards data based on product creation date."""
    conn = get_db_connection()
    if not conn: return {'total_products': 0, 'total_stocks': 0, 'low_stock': 0, 'out_of_stock': 0}
    cursor = conn.cursor(dictionary=True)
    stats = {}
    # Make sure end_date includes the whole day
    end_date_inclusive = end_date + timedelta(days=1)
    date_filter = "WHERE created_at >= %s AND created_at < %s"
    try:
        cursor.execute(f"SELECT COUNT(product_id) AS count FROM products {date_filter}", (start_date, end_date_inclusive))
        stats['total_products'] = cursor.fetchone()['count'] or 0
        cursor.execute(f"SELECT SUM(stocks) AS total FROM products {date_filter}", (start_date, end_date_inclusive))
        stats['total_stocks'] = cursor.fetchone()['total'] or 0
        cursor.execute(f"SELECT COUNT(product_id) AS count FROM products WHERE stocks > 0 AND stocks <= 10 AND created_at >= %s AND created_at < %s", (start_date, end_date_inclusive))
        stats['low_stock'] = cursor.fetchone()['count'] or 0
        cursor.execute(f"SELECT COUNT(product_id) AS count FROM products WHERE stocks = 0 AND created_at >= %s AND created_at < %s", (start_date, end_date_inclusive))
        stats['out_of_stock'] = cursor.fetchone()['count'] or 0
        print(f"DB: Fetched overview for {start_date} to {end_date}:", stats)
        return stats
    except mysql.connector.Error as err:
        print(f"DB error (get_dashboard_overview): {err}")
        return {'total_products': 0, 'total_stocks': 0, 'low_stock': 0, 'out_of_stock': 0}
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def get_inventory_health():
    """Fetches top 15 lowest stock products for the health bar chart."""
    conn = get_db_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    data = []
    try:
        query = "SELECT name, stocks FROM products ORDER BY stocks ASC LIMIT 15"
        cursor.execute(query)
        data = cursor.fetchall()
        print("DB: Fetched inventory health.")
    except mysql.connector.Error as err:
        print(f"DB error (get_inventory_health): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return data

def get_top_5_products_by_stock():
    """Returns top 5 products with the highest stock."""
    conn = get_db_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    data = []
    try:
        query = "SELECT name, stocks FROM products ORDER BY stocks DESC LIMIT 5"
        cursor.execute(query)
        data = cursor.fetchall()
        print("DB: Fetched top 5 products by stock.")
    except mysql.connector.Error as err:
        print(f"DB error (get_top_5_products_by_stock): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return data

def get_stock_distribution():
    """Fetches data for the pie chart (current stock levels)."""
    conn = get_db_connection()
    if not conn: return {'in_stock': 0, 'low_stock': 0, 'out_of_stock_count': 0}
    cursor = conn.cursor(dictionary=True)
    stats = {}
    try:
        cursor.execute("SELECT SUM(stocks) AS total FROM products WHERE stocks > 10")
        stats['in_stock'] = cursor.fetchone()['total'] or 0
        cursor.execute("SELECT SUM(stocks) AS total FROM products WHERE stocks > 0 AND stocks <= 10")
        stats['low_stock'] = cursor.fetchone()['total'] or 0
        cursor.execute("SELECT COUNT(product_id) AS count FROM products WHERE stocks = 0")
        stats['out_of_stock_count'] = cursor.fetchone()['count'] or 0
        print("DB: Fetched stock distribution:", stats)
        return stats
    except mysql.connector.Error as err:
        print(f"DB error (get_stock_distribution): {err}")
        return {'in_stock': 0, 'low_stock': 0, 'out_of_stock_count': 0}
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

# --- INVENTORY PANEL FUNCTIONS ---

def get_products():
    """Retrieves all products with brand and category names for the inventory table."""
    conn = get_db_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    products = []
    query = """
        SELECT
            p.product_id, p.name, p.product_code,
            b.name AS brand_name, c.name AS category_name,
            p.purchase_price, p.selling_price, p.stocks
        FROM products p
        LEFT JOIN brands b ON p.brand_id = b.brand_id
        LEFT JOIN categories c ON p.category_id = c.category_id
        ORDER BY p.name;
    """
    try:
        cursor.execute(query)
        products = cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"DB error (get_products): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return products

def delete_product(product_id):
    """Deletes a product by ID."""
    conn = get_db_connection()
    if not conn: return False
    cursor = conn.cursor()
    query = "DELETE FROM products WHERE product_id = %s"
    success = False
    try:
        cursor.execute(query, (product_id,))
        conn.commit()
        print(f"DB: Deleted product ID: {product_id}")
        success = True
    except mysql.connector.Error as err:
        print(f"DB error (delete_product): {err}")
        conn.rollback()
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return success

# --- Functions for Filters ---
def get_category_names():
    """Fetches category names from DB."""
    conn = get_db_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    names = []
    try:
        cursor.execute("SELECT name FROM categories ORDER BY name")
        names = [row['name'] for row in cursor.fetchall()]
        print("DB: Fetched category names.")
    except mysql.connector.Error as err:
        print(f"DB error (get_category_names): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return names

def get_brand_names():
    """Fetches brand names from DB."""
    conn = get_db_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    names = []
    try:
        cursor.execute("SELECT name FROM brands ORDER BY name")
        names = [row['name'] for row in cursor.fetchall()]
        print("DB: Fetched brand names.")
    except mysql.connector.Error as err:
        print(f"DB error (get_brand_names): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return names


# Add Product

def insert_product(name, code, category_id, brand_id, purchase_price, selling_price, stocks, image_path=None):
    """Inserts a new product into the database."""
    conn = get_db_connection()
    if not conn:
        return False, "Database connection failed."

    cursor = conn.cursor()
    query = """
        INSERT INTO products (name, product_code, category_id, brand_id,
                              purchase_price, selling_price, stocks, image_url, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
    """
    args = (name, code, category_id, brand_id, purchase_price, selling_price, stocks, image_path)
    success = False
    message = "Failed to insert product."
    try:
        cursor.execute(query, args)
        conn.commit()
        product_id = cursor.lastrowid # Get the ID of the inserted product
        print(f"DB: Inserted product '{name}' with ID: {product_id}")
        success = True
        message = "Product added successfully."
    except mysql.connector.Error as err:
        print(f"DB error (insert_product): {err}")
        conn.rollback()
        # Provide more specific error messages
        if err.errno == 1062: # Duplicate entry
             message = f"Error: Product Code '{code}' already exists."
        elif err.errno == 1452: # Foreign key constraint fails
            message = "Error: Invalid Brand or Category selected."
        else:
            message = f"Database error: {err.msg}"
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return success, message

# --- Add helper functions to get IDs for Comboboxes ---
def get_categories_dict():
    """Fetches categories as a dictionary {name: id}."""
    conn = get_db_connection()
    if not conn: return {}
    cursor = conn.cursor(dictionary=True)
    categories = {}
    try:
        cursor.execute("SELECT category_id, name FROM categories ORDER BY name")
        for row in cursor.fetchall():
            categories[row['name']] = row['category_id']
        print("DB: Fetched categories dictionary.")
    except mysql.connector.Error as err:
        print(f"DB error (get_categories_dict): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return categories

def get_brands_dict():
    """Fetches brands as a dictionary {name: id}."""
    conn = get_db_connection()
    if not conn: return {}
    cursor = conn.cursor(dictionary=True)
    brands = {}
    try:
        cursor.execute("SELECT brand_id, name FROM brands ORDER BY name")
        for row in cursor.fetchall():
            brands[row['name']] = row['brand_id']
        print("DB: Fetched brands dictionary.")
    except mysql.connector.Error as err:
        print(f"DB error (get_brands_dict): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return brands

# Add these functions to your database.py file

def get_product_details(product_id):
    """Fetches details for a single product by its ID, including category/brand names."""
    conn = get_db_connection()
    if not conn: return None
    cursor = conn.cursor(dictionary=True)
    product_details = None
    query = """
        SELECT
            p.product_id, p.name, p.product_code, p.category_id, p.brand_id,
            p.purchase_price, p.selling_price, p.stocks, p.image_url,
            c.name AS category_name, b.name AS brand_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN brands b ON p.brand_id = b.brand_id
        WHERE p.product_id = %s
    """
    try:
        cursor.execute(query, (product_id,))
        product_details = cursor.fetchone()
        if product_details:
             print(f"DB: Fetched details for product ID: {product_id}")
        else:
             print(f"DB Warning: Product ID {product_id} not found.")
    except mysql.connector.Error as err:
        print(f"DB error (get_product_details): {err}")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return product_details

def update_product(product_id, name, code, category_id, brand_id, purchase_price, selling_price, new_stock_level, image_path=None):
    """Updates an existing product in the database."""
    conn = get_db_connection()
    if not conn:
        return False, "Database connection failed."

    cursor = conn.cursor()
    # Build query dynamically based on whether image_path is provided
    if image_path is not None:
        query = """
            UPDATE products
            SET name = %s, product_code = %s, category_id = %s, brand_id = %s,
                purchase_price = %s, selling_price = %s, stocks = %s, image_url = %s,
                updated_at = NOW()
            WHERE product_id = %s
        """
        args = (name, code, category_id, brand_id, purchase_price, selling_price, new_stock_level, image_path, product_id)
    else: # Don't update image_url if no new image provided
        query = """
            UPDATE products
            SET name = %s, product_code = %s, category_id = %s, brand_id = %s,
                purchase_price = %s, selling_price = %s, stocks = %s,
                updated_at = NOW()
            WHERE product_id = %s
        """
        args = (name, code, category_id, brand_id, purchase_price, selling_price, new_stock_level, product_id)

    success = False
    message = "Failed to update product."
    try:
        cursor.execute(query, args)
        conn.commit()
        if cursor.rowcount > 0:
            print(f"DB: Updated product ID: {product_id}")
            success = True
            message = "Product updated successfully."
        else:
             message = f"Product ID {product_id} not found for update."

    except mysql.connector.Error as err:
        print(f"DB error (update_product): {err}")
        conn.rollback()
        if err.errno == 1062:
             message = f"Error: Product Code '{code}' might already exist for another product."
        elif err.errno == 1452:
            message = "Error: Invalid Brand or Category selected."
        else:
            message = f"Database error: {err.msg}"
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
    return success, message