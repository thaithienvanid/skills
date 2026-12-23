def redeem_credit(db, account_id: int, amount_cents: int) -> bool:
    bal = db.query_one('SELECT balance_cents FROM wallets WHERE account_id = ?', (account_id,))
    if bal is None or bal['balance_cents'] < amount_cents:
        return False
    new_bal = bal['balance_cents'] - amount_cents
    db.execute('UPDATE wallets SET balance_cents = ? WHERE account_id = ?', (new_bal, account_id))
    return True
