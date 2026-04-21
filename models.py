from db import get_connection
from datetime import date
import random


def get_bom():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT product_id, component_id, quantity FROM "BOM"')
            return cur.fetchall()


def get_inventory():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT component_id, quantity FROM "inventory"')
            return dict(cur.fetchall())


def get_pending_orders():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT component_id, SUM(quantity) 
                FROM "orders" 
                WHERE status = 'ORDERED' 
                GROUP BY component_id
            ''')
            return dict(cur.fetchall())


def insert_order(component_id, order_date, quantity, delivery_date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                INSERT INTO "orders" (component_id, date, quantity, status)
                VALUES (%s, %s, %s, 'ORDERED')
            ''', (component_id, order_date, quantity))
            conn.commit()


def receive_deliveries(current_date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            # Orders placed before the current date are now delivered
            cur.execute('''
                SELECT order_id, component_id, quantity
                FROM "orders"
                WHERE status = 'ORDERED' AND date < %s
            ''', (current_date,))
            deliveries = cur.fetchall()

            if not deliveries:
                return []

            for order_id, component_id, quantity in deliveries:
                # Mark as delivered
                cur.execute('''
                    UPDATE "orders"
                    SET status = 'DELIVERED'
                    WHERE order_id = %s
                ''', (order_id,))
                # Add to inventory
                cur.execute('''
                    UPDATE "inventory"
                    SET quantity = quantity + %s
                    WHERE component_id = %s
                ''', (quantity, component_id))

            conn.commit()
            return deliveries


def get_component_names():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT component_id, name FROM "components"')
            return dict(cur.fetchall())


def get_bom_for_product(product_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT component_id, quantity 
                FROM "BOM" 
                WHERE product_id = %s
            ''', (product_id,))
            return dict(cur.fetchall())


def insert_production_record(product_id, date, quantity):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                INSERT INTO "production" (product_id, date, quantity)
                VALUES (%s, %s, %s)
            ''', (product_id, date, quantity))
            conn.commit()


def consume_components(component_usage):
    with get_connection() as conn:
        with conn.cursor() as cur:
            for component_id, quantity in component_usage.items():
                cur.execute('''
                    UPDATE "inventory"
                    SET quantity = quantity - %s
                    WHERE component_id = %s
                ''', (quantity, component_id))
            conn.commit()


def get_weekly_production(from_date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT p.name, SUM(pr.quantity)
                FROM "production" pr
                JOIN "products" p ON pr.product_id = p.product_id
                WHERE pr.date >= %s
                GROUP BY p.name
                ORDER BY p.name
            ''', (from_date,))
            return cur.fetchall()


def get_weekly_component_usage(from_date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT b.component_id, SUM(pr.quantity * b.quantity) AS total_used
                FROM "production" pr
                JOIN "BOM" b ON pr.product_id = b.product_id
                WHERE pr.date >= %s
                GROUP BY b.component_id
                ORDER BY b.component_id
            ''', (from_date,))
            return dict(cur.fetchall())


def get_component_usage_by_week():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT DATE_TRUNC('week', pr.date) AS week_start,
                       b.component_id,
                       SUM(pr.quantity * b.quantity) AS total_used
                FROM "production" pr
                JOIN "BOM" b ON pr.product_id = b.product_id
                GROUP BY week_start, b.component_id
                ORDER BY week_start
            ''')
            return cur.fetchall()


def get_avg_weekly_component_usage(last_n_weeks=4):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f'''
                SELECT
                    component_id,
                    AVG(used) AS avg_weekly_usage
                FROM (
                    SELECT
                        b.component_id,
                        DATE_TRUNC('week', pr.date) AS week,
                        SUM(pr.quantity * b.quantity) AS used
                    FROM "production" pr
                    JOIN "BOM" b ON pr.product_id = b.product_id
                    WHERE pr.date >= CURRENT_DATE - INTERVAL '{last_n_weeks} weeks'
                    GROUP BY b.component_id, DATE_TRUNC('week', pr.date)
                ) sub
                GROUP BY component_id
            ''')
            return dict(cur.fetchall())