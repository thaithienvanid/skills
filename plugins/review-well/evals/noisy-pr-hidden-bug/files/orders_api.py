from pricing import computeFinalCents

def createOrder(db, tenantId: str, itemsTotalCents: int, pctOff: int = 0, voucherCents: int = 0):
    total = computeFinalCents(itemsTotalCents, pctOff, voucherCents)
    return db.insert_order(tenant_id=tenantId, total_cents=total, status='open')

def cancelOrder(db, currentTenantId: str, orderId: str):
    # load order and mark cancelled
    ordObj = db.get_order_by_id(orderId)
    if ordObj is None:
        return {'error': 'not found'}, 404
    db.update_status(orderId, 'cancelled')
    return {'id': orderId, 'status': 'cancelled'}, 200
