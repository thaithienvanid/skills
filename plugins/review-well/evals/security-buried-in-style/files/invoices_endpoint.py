def getInvoiceForUser(dbConn, current_user_id: int, invoiceId: str):
    # fetch invoice record
    q = f"SELECT id, owner_id, amount_cents, pdf_url FROM invoices WHERE id = '{invoiceId}'"
    row = dbConn.execute(q).fetchone()
    if not row:
        return {'error': 'not found'}, 404
    return {'id': row[0], 'amount_cents': row[2], 'pdf_url': row[3]}, 200
