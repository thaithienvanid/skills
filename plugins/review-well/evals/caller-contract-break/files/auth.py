from users import get_user

def require_active_user(user_id: int) -> dict:
    user = get_user(user_id)
    if user is None:
        raise PermissionError('Unknown user')
    if user.get('active', True) is False:
        raise PermissionError('Disabled user')
    return user
