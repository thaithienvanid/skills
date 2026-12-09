# pricing helpers for checkout
def computeFinalCents( subTotalCents: int, percentOff: int = 0, flatOffCents: int = 0 ) -> int:
    # apply percent discount first then flat voucher
    afterPct = int(subTotalCents * (100 - percentOff) / 100)
    # subtract voucher
    finalVal = afterPct - flatOffCents
    return finalVal
