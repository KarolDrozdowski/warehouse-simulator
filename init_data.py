from db import get_connection


def init_data():
    conn = get_connection()
    cur = conn.cursor()

    # === RESET DATABASE ===
    cur.execute('DELETE FROM "inventory_history"')
    cur.execute('DELETE FROM "orders"')
    cur.execute('DELETE FROM "production"')
    cur.execute('DELETE FROM "inventory"')
    cur.execute('DELETE FROM "BOM"')
    cur.execute('DELETE FROM "components"')
    cur.execute('DELETE FROM "products"')
    conn.commit()

    # === PRODUCTS ===
    products = [
        (1, 'Washing Machine'),
        (2, 'Vacuum Cleaner'),
        (3, 'Dryer')
    ]
    cur.executemany('INSERT INTO "products" (product_id, name) VALUES (%s, %s) ON CONFLICT DO NOTHING', products)

    # === COMPONENTS ===
    components = [
        (1, 'Electric Motor'),
        (2, 'Steel Drum'),
        (3, 'Control Panel'),
        (4, 'Water Pump'),
        (5, 'Heater'),
        (6, 'Filter'),
        (7, 'Suction Hose'),
        (8, 'Dust Bag'),
        (9, 'Brush'),
        (10, 'Fan'),
        (11, 'Thermostat'),
        (12, 'Plastic Housing'),
        (13, 'Power Cable'),
        (14, 'Screws and Fasteners'),
        (15, 'Rubber Seals')
    ]
    cur.executemany('INSERT INTO "components" (component_id, name) VALUES (%s, %s) ON CONFLICT DO NOTHING', components)

    # === BOM ===
    bom = [
        # Washing Machine
        (1, 1, 1),
        (1, 2, 1),
        (1, 3, 1),
        (1, 4, 1),
        (1, 5, 1),
        (1, 13, 1),
        (1, 14, 20),
        (1, 15, 5),
        # Vacuum Cleaner
        (2, 1, 1),
        (2, 6, 1),
        (2, 7, 1),
        (2, 8, 1),
        (2, 9, 3),
        (2, 12, 1),
        (2, 13, 1),
        (2, 14, 15),
        # Dryer
        (3, 1, 1),
        (3, 3, 1),
        (3, 5, 2),
        (3, 10, 1),
        (3, 11, 1),
        (3, 12, 1),
        (3, 13, 1),
        (3, 14, 18),
        (3, 15, 3),
    ]
    cur.executemany('INSERT INTO "BOM" (product_id, component_id, quantity) VALUES (%s, %s, %s)', bom)

    # === INITIAL INVENTORY ===
    inventory = [
        (1, 50), (2, 20), (3, 30), (4, 25), (5, 40),
        (6, 35), (7, 30), (8, 100), (9, 80), (10, 25),
        (11, 30), (12, 45), (13, 60), (14, 1000), (15, 200)
    ]
    cur.executemany('INSERT INTO "inventory" (component_id, quantity) VALUES (%s, %s)', inventory)

    conn.commit()
    cur.close()
    conn.close()
    print("Database has been reset and initialized.")

if __name__ == "__main__":
    init_data()
