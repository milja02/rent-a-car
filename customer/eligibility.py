from datetime import date


def rent_eligibility(status, expires_on, today):
    """A customer may rent when the account is active and the licence is still valid.

    The expiry date itself counts as valid.
    """
    blocked = status != "active"
    expired = expires_on < today

    if blocked and expired:
        return False, "Customer is blocked and the licence has expired."
    if blocked:
        return False, "Customer is blocked."
    if expired:
        return False, "Licence has expired."
    return True, ""
