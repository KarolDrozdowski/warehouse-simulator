from simulation import Simulation
from models import get_inventory, get_pending_orders, get_component_names
from init_data import init_data


def show_inventory():
    print("\nCurrent Inventory:")
    component_names = get_component_names()
    inventory = get_inventory()
    for component_id, quantity in sorted(inventory.items()):
        name = component_names.get(component_id, f"Component {component_id}")
        status = "LOW" if quantity < 20 else "OK"
        print(f"  - {name:<25}: {quantity:>4} units {status}")


def show_pending_orders():
    print("\nPending Component Orders:")
    component_names = get_component_names()
    pending = get_pending_orders()
    if not pending:
        print("  No pending orders.")
        return
    for component_id, quantity in sorted(pending.items()):
        name = component_names.get(component_id, f"Component {component_id}")
        print(f"  - {name:<25}: {quantity:>4} units")


def main():
    init_data()
    simulation = Simulation()
    print("MANUFACTURING SIMULATOR")
    print("==============================")

    while True:
        print(f"\nCurrent Week: {simulation.current_date}")
        print("=== Main Menu ===")
        print("1. Advance to next week")
        print("2. Show current inventory")
        print("3. Show pending component orders")
        print("4. Show weekly report")
        print("5. Show component usage chart")
        print("6. Exit")

        choice = input("Your choice: ").strip()

        if choice == "1":
            print("\n\n ===============================================")
            simulation.advance_week()
            simulation.process_deliveries()
            demand = simulation.simulate_demand()
            print("\nWeekly Product Demand:")
            product_names = {1: "Washing Machine", 2: "Vacuum Cleaner", 3: "Dryer"}

            for pid, qty in demand.items():
                print(f"  - {product_names.get(pid, f'Product {pid}')}: {qty} units")


            simulation.produce_products(demand)

            needs = simulation.calculate_component_needs(demand)
            orders = simulation.decide_orders(needs)
            simulation.place_orders(orders)

        elif choice == "2":
            show_inventory()

        elif choice == "3":
            show_pending_orders()

        elif choice == "4":
            simulation.print_weekly_report()

        elif choice == "5":
            simulation.plot_component_usage()

        elif choice == "6":
            print("Exiting simulation. Goodbye!")
            break

        else:
            print("Invalid option. Please enter 1–5.")


if __name__ == "__main__":
    main()
