import random
from datetime import date, timedelta
from collections import defaultdict

import matplotlib.pyplot as plt

from models import (get_bom, get_inventory, get_pending_orders, insert_order,
                    get_component_names, receive_deliveries, get_bom_for_product,
                    insert_production_record, consume_components, get_weekly_production,
                    get_weekly_component_usage, get_component_usage_by_week, get_avg_weekly_component_usage)


class Simulation:
    def __init__(self):
        self.current_date = date.today()
        self.unfulfilled_demand = {1: 0, 2: 0, 3: 0}

    def advance_week(self):
        self.current_date += timedelta(weeks=1)
        print(f"Week advanced to: {self.current_date}")

    def simulate_demand(self):
        # Random weekly demand + unfulfilled demand
        weekly_demand = {
            1: random.randint(5, 16),
            2: random.randint(8, 20),
            3: random.randint(4, 15)
        }

        # Add backlog from last week
        total_demand = {}
        for pid in weekly_demand:
            total_demand[pid] = weekly_demand[pid] + self.unfulfilled_demand.get(pid, 0)

        return total_demand

    def calculate_component_needs(self, product_demand):
        bom = get_bom()
        needs = {}
        for product_id, component_id, quantity in bom:
            if product_id in product_demand:
                total = product_demand[product_id] * quantity
                needs[component_id] = needs.get(component_id, 0) + total
        return needs

    def decide_orders(self, needs):
        stock = get_inventory()
        pending = get_pending_orders()
        safety_weeks = 2

        avg_usage = get_avg_weekly_component_usage(4)
        weeks_of_history = 0
        if avg_usage:
            weeks_of_history = 4  # In a real scenario, count actual weeks with data

        orders = {}
        for component_id in needs:
            if weeks_of_history < 4:
                required = needs[component_id] + needs[component_id] * safety_weeks
            else:
                forecast = avg_usage.get(component_id, 0) * safety_weeks
                required = max(needs[component_id], forecast)

            available = stock.get(component_id, 0) + pending.get(component_id, 0)
            if available < required:
                to_order = required - available
                rounded_order = ((to_order + 9) // 10) * 10
                orders[component_id] = rounded_order

        return orders

    def place_orders(self, orders):
        if not orders:
            print("\nNo component orders needed this week.")
            return

        print("\nPlacing component orders:")
        component_names = get_component_names()
        for component_id, quantity in orders.items():
            delivery_date = self.current_date + timedelta(days=random.randint(3, 5))
            insert_order(component_id, self.current_date, quantity, delivery_date)
            print(f"  - {component_names[component_id]}: {quantity} units (expected delivery: {delivery_date})")

    def process_deliveries(self):
        deliveries = receive_deliveries(self.current_date)
        if not deliveries:
            print("No component deliveries this week.")
            return

        component_names = get_component_names()
        print("\nComponents Delivered:")
        for _, component_id, quantity in deliveries:
            name = component_names.get(component_id, f"Component {component_id}")
            print(f"  - {name:<25}: {quantity} units")

    def produce_products(self, product_demand):
        print("\nProduction:")
        inventory = get_inventory()
        component_names = get_component_names()
        product_names = {1: "Washing Machine", 2: "Vacuum Cleaner", 3: "Dryer"}

        for product_id, planned_quantity in product_demand.items():
            bom = get_bom_for_product(product_id)
            max_possible = planned_quantity

            # Print info about backlog
            prev_backlog = self.unfulfilled_demand.get(product_id, 0)
            if prev_backlog > 0:
                print(
                    f"[INFO] Producing backlog: {prev_backlog} units of '{product_names[product_id]}' from previous weeks.")

            for component_id, qty_needed in bom.items():
                available = inventory.get(component_id, 0)
                max_units = available // qty_needed if qty_needed > 0 else float('inf')
                max_possible = min(max_possible, max_units)

            if max_possible == 0:
                print(f"[WARNING] No components available: unable to produce any units of '{product_names[product_id]}'.")
                self.unfulfilled_demand[product_id] = planned_quantity
                continue

            if max_possible < planned_quantity:
                print(f"[WARNING] Component shortage: planned {planned_quantity} units of '{product_names[product_id]}', produced only {max_possible} units.")
                # Remember arrears
                self.unfulfilled_demand[product_id] = planned_quantity - max_possible
            else:
                self.unfulfilled_demand[product_id] = 0

            total_usage = {cid: qty * max_possible for cid, qty in bom.items()}
            consume_components(total_usage)

            insert_production_record(product_id, self.current_date, max_possible)
            print(f"{product_names[product_id]}: {max_possible} units produced.")

    def print_weekly_report(self):
        print("\nWeekly Report")
        print("=" * 40)
        week_start = self.current_date - timedelta(days=7)

        # 1. Production Summary
        print("\nProduction Summary:")
        production = get_weekly_production(week_start)
        if production:
            for name, qty in production:
                print(f"  - {name:<20}: {qty} units")
        else:
            print("  No production this week.")

        # 2. Component Usage
        print("\nComponent Usage:")
        usage = get_weekly_component_usage(week_start)
        component_names = get_component_names()
        if usage:
            for cid, qty in usage.items():
                name = component_names.get(cid, f"Component {cid}")
                print(f"  - {name:<25}: {qty} units used")
        else:
            print("  No components used.")

        # 3. Current Inventory
        print("\nInventory Snapshot:")
        inventory = get_inventory()
        for cid, qty in sorted(inventory.items()):
            name = component_names.get(cid, f"Component {cid}")
            status = "⚠LOW" if qty < 20 else "OK"
            print(f"  - {name:<25}: {qty:>4} units {status}")
        print("=" * 40)

    def plot_component_usage(self):
        print("\nGenerating component usage chart...")
        raw_data = get_component_usage_by_week()
        component_names = get_component_names()

        # Data format: (week_start_date, component_id, total_used)
        usage_by_component = defaultdict(lambda: defaultdict(int))
        for week, cid, qty in raw_data:
            usage_by_component[cid][week] += qty

        # Prepare chart: show top 3 components (by total usage)
        total_usage = {
            cid: sum(week_data.values()) for cid, week_data in usage_by_component.items()
        }
        top_components = sorted(total_usage, key=total_usage.get, reverse=True)[:3]

        for cid in top_components:
            weeks = sorted(usage_by_component[cid])
            values = [usage_by_component[cid][w] for w in weeks]
            labels = [w.strftime('%Y-%m-%d') for w in weeks]
            name = component_names.get(cid, f"Component {cid}")

            plt.plot(labels, values, marker='o', label=name)

        plt.title("Top 3 Component Usage by Week")
        plt.xlabel("Week")
        plt.ylabel("Units Used")
        plt.xticks(rotation=45)
        plt.legend()
        plt.tight_layout()
        plt.show()



