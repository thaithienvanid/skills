USERS = {1: {'id': 1, 'role': 'admin', 'active': True}}

def get_user(user_id: int) -> dict:
    return USERS.get(user_id, {})
