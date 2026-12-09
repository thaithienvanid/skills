class ResultCache:
    def __init__(self):
        self._store: dict[str, dict] = {}

    def _bucket(self, key: str) -> str:
        return key.strip().lower()[:8]

    def set(self, key: str, value: dict) -> None:
        self._store[self._bucket(key)] = value

    def get(self, key: str) -> dict | None:
        return self._store.get(self._bucket(key))
