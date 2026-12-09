def sync_contacts(payload: dict, store: dict) -> int:
    count = 0
    for item in payload.get('contacts', []):
        try:
            cid = item['id']
            store[cid] = item['email'].strip().lower()
            count += 1
        except Exception:
            return 0
    return count
