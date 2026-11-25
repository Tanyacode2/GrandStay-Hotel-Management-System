
"""
Payment Service Module
Handles payment records and invoice generation.
"""

from db import get_db_connection
import uuid


def generate_invoice_number():
    return "INV" + uuid.uuid4().hex[:10].upper()


def create_payment(booking_id, payment_method):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Get booking details
        cursor.execute("""
            SELECT room_charge, booking_status
            FROM bookings
            WHERE booking_id = %s
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking:
            raise ValueError("Booking not found.")

        if booking["booking_status"] == "Cancelled":
            raise ValueError("Cannot pay for a cancelled booking.")

        # Check existing payment
        cursor.execute("""
            SELECT payment_id
            FROM payments
            WHERE booking_id = %s
        """, (booking_id,))

        if cursor.fetchone():
            raise ValueError("Payment already exists for this booking.")

        base_amount = booking["room_charge"]
        tax_amount = round(float(base_amount) * 0.05, 2)
        total_amount = round(float(base_amount) + tax_amount, 2)

        invoice_number = generate_invoice_number()

        cursor.execute("""
            INSERT INTO payments
            (booking_id, invoice_number, base_amount,
             tax_amount, total_amount, payment_method,
             payment_status)
            VALUES (%s, %s, %s, %s, %s, %s, 'Paid')
        """, (
            booking_id,
            invoice_number,
            base_amount,
            tax_amount,
            total_amount,
            payment_method
        ))

        connection.commit()

        return {
            "invoice_number": invoice_number,
            "base_amount": base_amount,
            "tax_amount": tax_amount,
            "total_amount": total_amount
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def get_all_payments():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                p.payment_id,
                p.invoice_number,
                g.full_name,
                r.room_number,
                p.base_amount,
                p.tax_amount,
                p.total_amount,
                p.payment_method,
                p.payment_status,
                p.payment_date
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            ORDER BY p.payment_date DESC
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

def get_unpaid_bookings():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                b.booking_id,
                b.booking_reference,
                g.full_name,
                r.room_number,
                b.room_charge
            FROM bookings b
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            LEFT JOIN payments p ON b.booking_id = p.booking_id
            WHERE p.payment_id IS NULL
            AND b.booking_status != 'Cancelled'
            ORDER BY b.booking_id DESC
        """

        cursor.execute(query)
        bookings = cursor.fetchall()

        

        return bookings

    finally:
        cursor.close()
        connection.close()



def get_payment_by_id(payment_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                p.payment_id,
                p.invoice_number,
                p.base_amount,
                p.tax_amount,
                p.total_amount,
                p.payment_method,
                p.payment_status,
                p.payment_date,
                b.booking_reference,
                g.full_name,
                r.room_number
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            WHERE p.payment_id = %s
        """

        cursor.execute(query, (payment_id,))
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

def refund_payment(booking_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT payment_status
            FROM payments
            WHERE booking_id = %s
        """, (booking_id,))

        payment = cursor.fetchone()

        if not payment:
            return False

        if payment["payment_status"] == "Refunded":
            raise ValueError("Payment is already refunded.")

        if payment["payment_status"] != "Paid":
            raise ValueError("Only paid bookings can be refunded.")

        cursor.execute("""
            UPDATE payments
            SET payment_status = 'Refunded'
            WHERE booking_id = %s
        """, (booking_id,))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
