"""
Booking Service Module.
-----------------------
Handles all business logic for room reservations, including:
- Checking room availability and preventing overlapping bookings
- Creating new booking records
- Modifying reservation dates
"""

from db import get_db_connection
from datetime import datetime
import uuid

def check_room_availability(room_id, check_in_date, check_out_date, exclude_booking_id=None):
    """
    Returns True if room is available, otherwise False.
    """

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
            SELECT COUNT(*) FROM bookings
            WHERE room_id = %s
            AND booking_status IN ('Booked', 'Active')
            AND check_in_date < %s
            AND check_out_date > %s
        """

        values = [room_id, check_out_date, check_in_date]

        if exclude_booking_id:
            query += " AND booking_id != %s"
            values.append(exclude_booking_id)

        cursor.execute(query, tuple(values))
        result = cursor.fetchone()

        return result[0] == 0

    finally:
        cursor.close()
        connection.close()



def book_room(guest_info, room_id, check_in_date, check_out_date):
    """
    Creates a booking after checking room availability.
    """

    # Convert dates into Python date objects
    if isinstance(check_in_date, str):
        check_in_date = datetime.strptime(check_in_date, "%Y-%m-%d").date()

    if isinstance(check_out_date, str):
        check_out_date = datetime.strptime(check_out_date, "%Y-%m-%d").date()

    # Validate dates
    if check_out_date <= check_in_date:
        raise ValueError("Check-out date must be after check-in date.")

    # Check room availability
    if not check_room_availability(room_id, check_in_date, check_out_date):
        raise ValueError("Room is not available for these dates.")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get room price and status
        cursor.execute(
            "SELECT price_per_night, status FROM rooms WHERE room_id = %s",
            (room_id,)
        )

        room = cursor.fetchone()

        if not room:
            raise ValueError("Room does not exist.")

        price_per_night, room_status = room

        if room_status == "Maintenance":
            raise ValueError("Room is under maintenance.")

        # Calculate total nights and charges
        total_nights = (check_out_date - check_in_date).days
        room_charge = price_per_night * total_nights

        # Find guest using phone number
        cursor.execute(
            "SELECT guest_id FROM guests WHERE phone = %s",
            (guest_info["phone"],)
        )

        guest = cursor.fetchone()

        if guest:
            guest_id = guest[0]

        else:
            # Register new guest
            cursor.execute("""
                INSERT INTO guests
                (full_name, email, phone, id_proof_type,
                 id_proof_number, address)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                guest_info["full_name"],
                guest_info.get("email"),
                guest_info["phone"],
                guest_info.get("id_proof_type"),
                guest_info.get("id_proof_number"),
                guest_info.get("address")
            ))

            guest_id = cursor.lastrowid

        # Generate unique booking reference
        booking_reference = "BK" + uuid.uuid4().hex[:10].upper()

        # Create booking
        cursor.execute("""
            INSERT INTO bookings
            (booking_reference, room_id, guest_id,
             check_in_date, check_out_date,
             total_nights, room_charge, booking_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'Booked')
        """, (
            booking_reference,
            room_id,
            guest_id,
            check_in_date,
            check_out_date,
            total_nights,
            room_charge
        ))

        booking_id = cursor.lastrowid

        connection.commit()

        return {
            "booking_id": booking_id,
            "booking_reference": booking_reference,
            "total_nights": total_nights,
            "room_charge": room_charge
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()




def update_booking_dates(booking_id, new_check_in_date, new_check_out_date):
    """
    Updates booking dates and recalculates charges.
    """

    # Convert dates
    if isinstance(new_check_in_date, str):
        new_check_in_date = datetime.strptime(
            new_check_in_date, "%Y-%m-%d"
        ).date()

    if isinstance(new_check_out_date, str):
        new_check_out_date = datetime.strptime(
            new_check_out_date, "%Y-%m-%d"
        ).date()

    if new_check_out_date <= new_check_in_date:
        raise ValueError("Check-out must be after check-in.")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Find existing booking
        cursor.execute("""
            SELECT room_id, booking_status
            FROM bookings
            WHERE booking_id = %s
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking:
            raise ValueError("Booking not found.")

        room_id, status = booking

        if status in ("Cancelled", "Completed"):
            raise ValueError("This booking cannot be updated.")

        # Check room availability
        if not check_room_availability(
            room_id,
            new_check_in_date,
            new_check_out_date,
            booking_id
        ):
            raise ValueError("Room is not available for these dates.")

        # Get room price
        cursor.execute("""
            SELECT price_per_night
            FROM rooms
            WHERE room_id = %s
        """, (room_id,))

        price = cursor.fetchone()[0]

        # Calculate new charges
        total_nights = (
            new_check_out_date - new_check_in_date
        ).days

        room_charge = price * total_nights

        # Update booking
        cursor.execute("""
            UPDATE bookings
            SET check_in_date = %s,
                check_out_date = %s,
                total_nights = %s,
                room_charge = %s
            WHERE booking_id = %s
        """, (
            new_check_in_date,
            new_check_out_date,
            total_nights,
            room_charge,
            booking_id
        ))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()




def get_all_bookings():
    """
    Retrieves all bookings with guest, room, and payment information.
    """

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                b.booking_id,
                b.booking_reference,
                g.full_name,
                g.phone,
                r.room_number,
                r.room_type,
                b.check_in_date,
                b.check_out_date,
                b.total_nights,
                b.room_charge,
                b.booking_status,
                p.payment_status
            FROM bookings b
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            LEFT JOIN payments p ON b.booking_id = p.booking_id
            ORDER BY b.created_at DESC
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def cancel_booking(booking_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT booking_status
            FROM bookings
            WHERE booking_id = %s
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking:
            raise ValueError("Booking not found.")

        if booking["booking_status"] == "Cancelled":
            raise ValueError("Booking is already cancelled.")

        if booking["booking_status"] == "Completed":
            raise ValueError("Completed bookings cannot be cancelled.")

        cursor.execute("""
            UPDATE bookings
            SET booking_status = 'Cancelled'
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

def check_in_guest(booking_id):
    """
    Checks in a guest and marks their room as occupied.
    """

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Find the booking and its room
        cursor.execute("""
            SELECT room_id, booking_status
            FROM bookings
            WHERE booking_id = %s
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking:
            return False, "Booking not found."

        if booking["booking_status"] != "Booked":
            return False, "Only booked reservations can be checked in."

        room_id = booking["room_id"]

        # Check room status
        cursor.execute("""
            SELECT status
            FROM rooms
            WHERE room_id = %s
        """, (room_id,))

        room = cursor.fetchone()

        if not room or room["status"] != "Available":
            return False, "Room is not available for check-in."

        # Update booking status
        cursor.execute("""
            UPDATE bookings
            SET booking_status = 'Active'
            WHERE booking_id = %s
        """, (booking_id,))

        # Update room status
        cursor.execute("""
            UPDATE rooms
            SET status = 'Occupied'
            WHERE room_id = %s
        """, (room_id,))

        connection.commit()

        return True, "Guest checked in successfully."

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def get_active_bookings():
    """
    Retrieves all active bookings for guest checkout.
    """

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                b.booking_id,
                b.booking_reference,
                g.full_name,
                g.phone,
                r.room_number,
                r.room_type,
                b.check_in_date,
                b.check_out_date,
                b.total_nights,
                b.room_charge,
                b.booking_status,
                p.payment_status
            FROM bookings b
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            LEFT JOIN payments p ON b.booking_id = p.booking_id
            WHERE b.booking_status = 'Active'
            ORDER BY b.check_out_date ASC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def checkout_guest(booking_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT room_id, booking_status
            FROM bookings
            WHERE booking_id = %s
            FOR UPDATE
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking:
            return False, "Booking not found."

        if booking["booking_status"] != "Active":
            return False, "Only active bookings can be checked out."

        # Verify payment is completed
        cursor.execute("""
            SELECT payment_status
            FROM payments
            WHERE booking_id = %s
        """, (booking_id,))

        payment = cursor.fetchone()

        if not payment or payment["payment_status"] != "Paid":
            return False, "Please complete payment before checkout."

        # Complete booking
        cursor.execute("""
            UPDATE bookings
            SET booking_status = 'Completed'
            WHERE booking_id = %s
        """, (booking_id,))

        # Release room
        cursor.execute("""
            UPDATE rooms
            SET status = 'Available'
            WHERE room_id = %s
              AND status = 'Occupied'
        """, (booking["room_id"],))

        if cursor.rowcount != 1:
            raise ValueError("Room is not marked as occupied.")

        connection.commit()
        return True, "Guest checked out successfully!"

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
