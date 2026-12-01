def periods_overlap(start_a, end_a, start_b, end_b):
    """Two bookings overlap when each starts before the other ends."""
    return start_a < end_b and end_a > start_b


def find_overlap(bookings, pickup_on, return_on, ignore_id=None):
    for booking in bookings:
        if booking["id"] == ignore_id:
            continue
        if periods_overlap(booking["pickup_on"], booking["return_on"], pickup_on, return_on):
            return booking["id"]
    return None
