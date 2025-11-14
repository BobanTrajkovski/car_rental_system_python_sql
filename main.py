from modules.client import Client
from modules.car import Car
from modules.rental import Rental
from modules.database import Database
from modules.logger import Logger

def main():
    db = Database("database/data.db")
    logger = Logger("logs/actions_log.csv", "logs/error_log.txt")

    current_client = None

    while True:
        if not current_client:
            print("\nWelcome to Car Rental System")
            print("1. Login")
            print("2. Register")
            print("3. Exit")
            choice = input("Select an option: ")

            if choice == "1":
                email_or_id = input("Enter email or client ID: ")
                client = Client(db, logger)
                try:
                    current_client = client.login(email_or_id)
                    print(f"Welcome back, {current_client.name}!")
                except Exception as e:
                    print(f"Login failed: {e}")

            elif choice == "2":
                client = Client(db, logger)
                try:
                    current_client = client.register()
                    print(f"Registration successful. Welcome, {current_client.name}!")
                except Exception as e:
                    print(f"Registration failed: {e}")

            elif choice == "3":
                print("Goodbye!")
                break

            else:
                print("Invalid option. Please try again.")

        else:
            print(f"\nHello, {current_client.name}!")
            print("1. View Available Cars")
            print("2. Rent a Car")
            print("3. Return a Car")
            print("4. View My Rentals")
            print("5. Update Profile")
            print("6. View Statistics")
            print("7. Logout")

            choice = input("Select an option: ")

            car_obj = Car(db, logger)
            rental_obj = Rental(db, logger)
            client_obj = Client(db, logger)

            try:
                if choice == "1":
                    car_obj.list_available()

                elif choice == "2":
                    car_id = input("Enter Car ID to rent: ")
                    days = int(input("Number of rental days: "))
                    rental_obj.rent_car(current_client.id, car_id, days)

                elif choice == "3":
                    rental_id = input("Enter Rental ID or Car ID to return: ")
                    rental_obj.return_car(rental_id)

                elif choice == "4":
                    rental_obj.view_rentals(current_client.id)

                elif choice == "5":
                    client_obj.update_profile(current_client.id)

                elif choice == "6":
                    rental_obj.get_statistics(current_client.id)

                elif choice == "7":
                    print(f"Goodbye, {current_client.name}!")
                    current_client = None

                else:
                    print("Invalid option. Please try again.")

            except Exception as e:
                print(f"Error: {e}")

if __name__ == "__main__":
    main()
