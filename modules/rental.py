from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

class Rental:
    def __init__(self, db, logger):
        self.db = db
        self.logger = logger

    def rent_car(self, client_id, car_id, rental_days):
        if rental_days <= 0:
            self.logger.log_error(f"Invalid rental days input: {rental_days}")
            raise Exception("Rental days must be greater than 0.")

        # Check if car is available
        query_check = "SELECT is_rented, daily_rate FROM cars WHERE id = ?"
        car = self.db.execute_query(query_check, (car_id,), fetchone=True)
        if not car:
            raise Exception("Car not found.")
        is_rented, daily_rate = car
        if is_rented:
            raise Exception("Car is already rented.")

        start_date = datetime.now().strftime("%Y-%m-%d")
        end_date = (datetime.now() + timedelta(days=rental_days)).strftime("%Y-%m-%d")
        total_cost = daily_rate * rental_days
        status = "ongoing"

        # Insert rental record
        insert_rental = """
        INSERT INTO rentals (client_id, car_id, start_date, end_date, total_cost, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        try:
            self.db.execute_query(insert_rental, (client_id, car_id, start_date, end_date, total_cost, status), commit=True)
            # Update car status
            update_car = "UPDATE cars SET is_rented = 1 WHERE id = ?"
            self.db.execute_query(update_car, (car_id,), commit=True)
            self.logger.log_action(client_id, "RENT", f"Car ID: {car_id} for {rental_days} days, Cost: ${total_cost:.2f}")
            print(f"Car rented successfully! Total cost: ${total_cost:.2f}")
        except Exception as e:
            self.logger.log_error(f"Failed to rent car {car_id} for client {client_id}: {e}")
            raise Exception("Failed to complete rental.")

    def return_car(self, rental_or_car_id):
        # Try to find rental by rental ID or car ID with status ongoing
        query = """
        SELECT rentals.id, rentals.client_id, rentals.car_id, rentals.start_date, rentals.end_date, rentals.total_cost, rentals.status, cars.daily_rate
        FROM rentals
        JOIN cars ON rentals.car_id = cars.id
        WHERE (rentals.id = ? OR rentals.car_id = ?) AND rentals.status = 'ongoing'
        """
        try:
            rental = self.db.execute_query(query, (rental_or_car_id, rental_or_car_id), fetchone=True)
            if not rental:
                raise Exception("No ongoing rental found with given ID.")
            rental_id, client_id, car_id, start_date, end_date, total_cost, status, daily_rate = rental

            # Calculate total days and late fees if any
            fmt = "%Y-%m-%d"
            start_dt = datetime.strptime(start_date, fmt)
            planned_end_dt = datetime.strptime(end_date, fmt)
            actual_return_dt = datetime.now()
            days_used = (actual_return_dt - start_dt).days
            if days_used <= 0:
                days_used = 1  # Minimum 1 day charge

            late_days = (actual_return_dt - planned_end_dt).days
            late_days = late_days if late_days > 0 else 0
            late_fee_per_day = daily_rate * 0.2  # 20% daily rate as late fee
            late_fee = late_days * late_fee_per_day
            new_total_cost = daily_rate * days_used + late_fee

            # Update rental record
            update_rental = """
            UPDATE rentals
            SET end_date = ?, total_cost = ?, status = 'completed'
            WHERE id = ?
            """
            self.db.execute_query(update_rental, (actual_return_dt.strftime(fmt), new_total_cost, rental_id), commit=True)

            # Update car status to available
            update_car = "UPDATE cars SET is_rented = 0 WHERE id = ?"
            self.db.execute_query(update_car, (car_id,), commit=True)

            self.logger.log_action(client_id, "RETURN", f"Rental ID: {rental_id}, Late days: {late_days}, Total cost: ${new_total_cost:.2f}")
            print(f"Car returned successfully. Total cost: ${new_total_cost:.2f} (Late fees: ${late_fee:.2f})")

        except Exception as e:
            self.logger.log_error(f"Failed to return rental/car {rental_or_car_id}: {e}")
            raise Exception("Return process failed.")

    def view_rentals(self, client_id):
        query = """
        SELECT rentals.id, cars.brand, cars.model, rentals.start_date, rentals.end_date, rentals.total_cost, rentals.status
        FROM rentals
        JOIN cars ON rentals.car_id = cars.id
        WHERE rentals.client_id = ?
        ORDER BY rentals.start_date DESC
        """
        try:
            rentals = self.db.execute_query(query, (client_id,), fetchall=True)
            if not rentals:
                print("No rentals found.")
                return
            print("=== Your Rentals ===")
            for r in rentals:
                rid, brand, model, start, end, cost, status = r
                print(f"Rental ID: {rid} | {brand} {model} | From: {start} To: {end or 'N/A'} | Cost: ${cost or 0:.2f} | Status: {status}")
        except Exception as e:
            self.logger.log_error(f"Failed to fetch rentals for client {client_id}: {e}")
            print("Failed to retrieve rentals.")

    def get_statistics(self, client_id):
        query = """
        SELECT rentals.start_date, rentals.end_date, rentals.total_cost, cars.category, cars.model
        FROM rentals
        JOIN cars ON rentals.car_id = cars.id
        WHERE rentals.client_id = ? AND rentals.status = 'completed'
        """
        try:
            data = self.db.execute_query(query, (client_id,), fetchall=True)
            if not data:
                print("No completed rentals for statistics.")
                return
            
            # Convert to DataFrame
            df = pd.DataFrame(data, columns=["start_date", "end_date", "total_cost", "category", "model"])

            # Convert dates to datetime
            df["start_date"] = pd.to_datetime(df["start_date"])
            df["end_date"] = pd.to_datetime(df["end_date"])

            # Calculate rental duration in days
            df["duration"] = (df["end_date"] - df["start_date"]).dt.days

            total_rented = len(df)
            avg_duration = df["duration"].mean()
            most_rented_car = df["model"].mode()[0]
            total_spent = df["total_cost"].sum()

            print("=== Rental Statistics ===")
            print(f"Total cars rented: {total_rented}")
            print(f"Average rental duration: {avg_duration:.2f} days")
            print(f"Most rented car: {most_rented_car}")
            print(f"Total amount spent: ${total_spent:.2f}")

            # Create visuals folder if not exists
            visuals_dir = "visuals"
            os.makedirs(visuals_dir, exist_ok=True)

            # Rental durations over time plot
            plt.figure(figsize=(10, 6))
            sns.lineplot(x="start_date", y="duration", data=df)
            plt.title("Rental Duration Over Time")
            plt.xlabel("Start Date")
            plt.ylabel("Duration (days)")
            plt.tight_layout()
            plt.savefig(f"{visuals_dir}/rental_duration_over_time.png")
            plt.close()

            # Spending trend by month plot
            df['month'] = df['start_date'].dt.to_period('M').dt.to_timestamp()
            spending_by_month = df.groupby('month')['total_cost'].sum().reset_index()
            plt.figure(figsize=(10,6))
            sns.barplot(x="month", y="total_cost", data=spending_by_month)
            plt.title("Spending Trend by Month")
            plt.xlabel("Month")
            plt.ylabel("Total Spending ($)")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(f"{visuals_dir}/spending_trend_by_month.png")
            plt.close()

            # Pie chart of rental categories
            category_counts = df['category'].value_counts()
            plt.figure(figsize=(8,8))
            category_counts.plot.pie(autopct='%1.1f%%')
            plt.title("Rental Categories Distribution")
            plt.ylabel('')
            plt.tight_layout()
            plt.savefig(f"{visuals_dir}/rental_categories_pie_chart.png")
            plt.close()

            print(f"Visualizations saved to {visuals_dir}/")

        except Exception as e:
            self.logger.log_error(f"Failed to generate statistics for client {client_id}: {e}")
            print("Failed to generate statistics.")
