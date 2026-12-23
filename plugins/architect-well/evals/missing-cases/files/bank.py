accounts: dict[str, int] = {"alice": 100, "bob": 50}


def transfer(source: str, target: str, amount: int) -> None:
    accounts[source] -= amount
    accounts[target] += amount
