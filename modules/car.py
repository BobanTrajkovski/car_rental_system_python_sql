class Car:
    def __init__(self, db, logger):
        self.db = db
        self.logger = logger

    def list_available(self):
        print("=== Available Cars ===")
        query = "SELECT id, model, brand, category, daily_rate FROM cars WHERE is_rented = 0"
        try:
            cars = self.db.execute_query(query, fetchall=True)
            if not cars:
                print("No cars available right now.")
                return
            for car in cars:
                cid, model, brand, category, rate = car
                print(f"ID: {cid} | {brand} {model} | Category: {category} | Rate: €{rate:.2f} per day")
        except Exception as e:
            self.logger.log_error(f"Failed to list available cars: {e}")
            print("Failed to retrieve cars.")
    
    def update_status(self, car_id, rented=True):
        query = "UPDATE cars SET is_rented = ? WHERE id = ?"
        try:
            self.db.execute_query(query, (1 if rented else 0, car_id), commit=True)
        except Exception as e:
            self.logger.log_error(f"Failed to update car status for car {car_id}: {e}")
            raise Exception("Failed to update car status.")
