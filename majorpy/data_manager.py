"""
data_manager.py
----------------
MySQL data-access layer for the MediCare Pharmacy Management System.
Replaces the old sqlite3 implementation with mysql.connector.
All SQL placeholders use %s (MySQL style) instead of ? (SQLite style).
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta

# ------------------------------------------------------------------
# MySQL connection configuration
# ------------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "poovizhi",
    "database": "medicare_pharmacy"
}


def get_connection():
    """Create and return a new MySQL connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        raise ConnectionError(f"Could not connect to MySQL database: {e}")


class DataManager:
    """Handles all database operations for the pharmacy system."""

    # ------------------------------------------------------------
    # LOGIN
    # ------------------------------------------------------------
    def verify_login(self, username, password):
        """Return the user record (dict) if credentials are valid, else None."""
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (username, password)
            )
            user = cursor.fetchone()
            return user
        finally:
            cursor.close()
            conn.close()

    def create_user(self, username, password, full_name="", role="admin"):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, %s)",
                (username, password, full_name, role)
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    # ------------------------------------------------------------
    # MEDICINE MANAGEMENT
    # ------------------------------------------------------------
    def add_medicine(self, name, category, manufacturer, batch_no,
                      quantity, unit_price, reorder_level, expiry_date):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO medicines
                   (name, category, manufacturer, batch_no, quantity,
                    unit_price, reorder_level, expiry_date)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (name, category, manufacturer, batch_no, quantity,
                 unit_price, reorder_level, expiry_date)
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    def update_medicine(self, medicine_id, name, category, manufacturer, batch_no,
                         quantity, unit_price, reorder_level, expiry_date):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """UPDATE medicines
                   SET name = %s, category = %s, manufacturer = %s, batch_no = %s,
                       quantity = %s, unit_price = %s, reorder_level = %s, expiry_date = %s
                   WHERE id = %s""",
                (name, category, manufacturer, batch_no, quantity,
                 unit_price, reorder_level, expiry_date, medicine_id)
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()
            conn.close()

    def delete_medicine(self, medicine_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM medicines WHERE id = %s", (medicine_id,))
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()
            conn.close()

    def get_all_medicines(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM medicines ORDER BY name ASC")
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def get_medicine_by_id(self, medicine_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM medicines WHERE id = %s", (medicine_id,))
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()

    def search_medicines(self, keyword):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            like = f"%{keyword}%"
            cursor.execute(
                """SELECT * FROM medicines
                   WHERE name LIKE %s OR category LIKE %s
                      OR manufacturer LIKE %s OR batch_no LIKE %s
                   ORDER BY name ASC""",
                (like, like, like, like)
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    # ------------------------------------------------------------
    # STOCK MANAGEMENT
    # ------------------------------------------------------------
    def adjust_stock(self, medicine_id, quantity_change):
        """Add (positive) or remove (negative) stock quantity."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE medicines SET quantity = quantity + %s WHERE id = %s",
                (quantity_change, medicine_id)
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()
            conn.close()

    def set_stock(self, medicine_id, new_quantity):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE medicines SET quantity = %s WHERE id = %s",
                (new_quantity, medicine_id)
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()
            conn.close()

    def get_low_stock_medicines(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM medicines WHERE quantity <= reorder_level ORDER BY quantity ASC"
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def get_expiring_medicines(self, days=90):
        """Medicines expiring within the given number of days (including already expired)."""
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT *, DATEDIFF(expiry_date, CURDATE()) AS days_left
                   FROM medicines
                   WHERE expiry_date IS NOT NULL
                     AND expiry_date <= DATE_ADD(CURDATE(), INTERVAL %s DAY)
                   ORDER BY expiry_date ASC""",
                (days,)
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    # ------------------------------------------------------------
    # BILLING SYSTEM
    # ------------------------------------------------------------
    def generate_invoice_no(self):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM sales")
            count = cursor.fetchone()[0]
            return f"INV-{count + 1:05d}"
        finally:
            cursor.close()
            conn.close()

    def create_sale(self, customer_name, customer_phone, items):
        """
        items: list of dicts -> [{medicine_id, medicine_name, quantity, unit_price}, ...]
        Creates the sale header + line items and decreases stock accordingly.
        Returns the invoice number.
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            total_amount = sum(item["quantity"] * item["unit_price"] for item in items)

            cursor.execute("SELECT COUNT(*) FROM sales")
            count = cursor.fetchone()[0]
            invoice_no = f"INV-{count + 1:05d}"

            cursor.execute(
                """INSERT INTO sales (invoice_no, customer_name, customer_phone, total_amount)
                   VALUES (%s, %s, %s, %s)""",
                (invoice_no, customer_name or "Walk-in Customer", customer_phone, total_amount)
            )
            sale_id = cursor.lastrowid

            for item in items:
                subtotal = item["quantity"] * item["unit_price"]
                cursor.execute(
                    """INSERT INTO sale_items
                       (sale_id, medicine_id, medicine_name, quantity, unit_price, subtotal)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (sale_id, item["medicine_id"], item["medicine_name"],
                     item["quantity"], item["unit_price"], subtotal)
                )
                cursor.execute(
                    "UPDATE medicines SET quantity = quantity - %s WHERE id = %s",
                    (item["quantity"], item["medicine_id"])
                )

            conn.commit()
            return invoice_no, sale_id, total_amount
        except Error:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    # ------------------------------------------------------------
    # SALES HISTORY
    # ------------------------------------------------------------
    def get_all_sales(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM sales ORDER BY sale_date DESC")
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def get_sale_items(self, sale_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM sale_items WHERE sale_id = %s", (sale_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def search_sales(self, keyword):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            like = f"%{keyword}%"
            cursor.execute(
                """SELECT * FROM sales
                   WHERE invoice_no LIKE %s OR customer_name LIKE %s
                   ORDER BY sale_date DESC""",
                (like, like)
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    # ------------------------------------------------------------
    # REPORTS
    # ------------------------------------------------------------
    def get_total_sales_summary(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT COUNT(*) AS total_invoices,
                          COALESCE(SUM(total_amount), 0) AS total_revenue
                   FROM sales"""
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()

    def get_sales_between(self, start_date, end_date):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT * FROM sales
                   WHERE DATE(sale_date) BETWEEN %s AND %s
                   ORDER BY sale_date DESC""",
                (start_date, end_date)
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def get_top_selling_medicines(self, limit=10):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT medicine_name, SUM(quantity) AS total_qty_sold,
                          SUM(subtotal) AS total_revenue
                   FROM sale_items
                   GROUP BY medicine_name
                   ORDER BY total_qty_sold DESC
                   LIMIT %s""",
                (limit,)
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def get_inventory_value(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT COALESCE(SUM(quantity * unit_price), 0) AS inventory_value,
                          COALESCE(SUM(quantity), 0) AS total_units
                   FROM medicines"""
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()

    def get_dashboard_stats(self):
        """Aggregate stats used on the Dashboard screen."""
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            stats = {}

            cursor.execute("SELECT COUNT(*) AS c FROM medicines")
            stats["total_medicines"] = cursor.fetchone()["c"]

            cursor.execute("SELECT COUNT(*) AS c FROM medicines WHERE quantity <= reorder_level")
            stats["low_stock_count"] = cursor.fetchone()["c"]

            cursor.execute(
                "SELECT COUNT(*) AS c FROM medicines WHERE expiry_date <= DATE_ADD(CURDATE(), INTERVAL 90 DAY)"
            )
            stats["expiring_count"] = cursor.fetchone()["c"]

            cursor.execute("SELECT COUNT(*) AS c, COALESCE(SUM(total_amount),0) AS r FROM sales")
            row = cursor.fetchone()
            stats["total_invoices"] = row["c"]
            stats["total_revenue"] = row["r"]

            cursor.execute(
                """SELECT COUNT(*) AS c, COALESCE(SUM(total_amount),0) AS r
                   FROM sales WHERE DATE(sale_date) = CURDATE()"""
            )
            row = cursor.fetchone()
            stats["today_invoices"] = row["c"]
            stats["today_revenue"] = row["r"]

            return stats
        finally:
            cursor.close()
            conn.close()


# ------------------------------------------------------------------
# Quick standalone test (run: python data_manager.py)
# ------------------------------------------------------------------
if __name__ == "__main__":
    dm = DataManager()
    try:
        print("Testing MySQL connection...")
        meds = dm.get_all_medicines()
        print(f"Connected successfully. {len(meds)} medicines found.")
    except ConnectionError as e:
        print(e)
