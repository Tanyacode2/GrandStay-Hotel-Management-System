"""
Billing and Payment Service Module.
-----------------------------------
Handles guest checkout, calculation of the final bill, tax computations,
and payment record generation.
"""


def calculate_final_bill(booking_id, tax_percentage=12.0):
    """
    Computes total nights, room rate, taxes, and final payable amount.
    Returns a dictionary of calculated values.
    """
    pass


def checkout_guest(booking_id, payment_method):
    """
    Finalizes checkout:
    1. Calculates final bill amount and taxes.
    2. Records the transaction in the payments table.
    3. Updates booking status to 'Completed'.
    4. Updates room status to 'Available'.
    """
    pass


def get_payment_details(booking_id):
    """
    Retrieves the receipt / invoice payment details for a completed booking.
    """
    pass
