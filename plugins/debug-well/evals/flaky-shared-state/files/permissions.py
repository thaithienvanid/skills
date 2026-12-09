ROLE_DEFAULTS = {
    'guest': ['read'],
    'editor': ['read', 'write'],
}

def effective_scopes(role: str, extra: list[str] | None = None) -> list[str]:
    scopes = ROLE_DEFAULTS[role]
    if extra:
        scopes.extend(extra)
    return scopes
