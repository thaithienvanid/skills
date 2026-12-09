def _strip_plus_tag(verified_email: str) -> str:
    # Only called by normalize_signup_email after format check
    return verified_email.split('+')[0]

def normalize_signup_email(raw) -> str:
    if not isinstance(raw, str) or '@' not in raw:
        raise ValueError('invalid email')
    cleaned = raw.strip().lower()
    local, sep, domain = cleaned.rpartition('@')
    if not local or not domain:
        raise ValueError('invalid email')
    return _strip_plus_tag(f'{local}@{domain}')
