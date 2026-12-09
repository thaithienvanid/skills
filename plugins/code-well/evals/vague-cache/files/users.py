import time

def fetch_from_db(user_id):
    time.sleep(0.5)  # simulate a slow query
    return {"id": user_id, "name": f"user{user_id}"}

def get_user(user_id):
    return fetch_from_db(user_id)
