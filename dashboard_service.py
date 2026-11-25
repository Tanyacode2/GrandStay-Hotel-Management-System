
from db import get_db_connection


def get_dashboard_stats():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        stats = {}

        # Total rooms
        cursor.execute("SELECT COUNT(*) AS total FROM rooms")
        stats["total_rooms"] = cursor.fetchone()["total"]

        # Total guests
        cursor.execute("SELECT COUNT(*) AS total FROM guests")
        stats["total_guests"] = cursor.fetchone()["total"]

        # Total bookings
        cursor.execute("SELECT COUNT(*) AS total FROM bookings")
        stats["total_bookings"] = cursor.fetchone()["total"]

        # Room availability
        cursor.execute("""
            SELECT
                SUM(CASE WHEN status = 'Available' THEN 1 ELSE 0 END) AS available,
                SUM(CASE WHEN status = 'Occupied' THEN 1 ELSE 0 END) AS occupied
            FROM rooms
        """)
        room_data = cursor.fetchone()
        stats["available_rooms"] = room_data["available"] or 0
        stats["occupied_rooms"] = room_data["occupied"] or 0

        # Total revenue from paid payments
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS revenue
            FROM payments
            WHERE payment_status = 'Paid'
        """)
        stats["total_revenue"] = cursor.fetchone()["revenue"]
        
        cursor.execute("""
            SELECT
                COUNT(CASE WHEN booking_status = 'Booked' THEN 1 END) AS booked,
                COUNT(CASE WHEN booking_status = 'Active' THEN 1 END) AS active,
                COUNT(CASE WHEN booking_status = 'Completed' THEN 1 END) AS completed,
                COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END) AS cancelled
            FROM bookings
        """)

        booking_data = cursor.fetchone()

        stats["booked_bookings"] = booking_data["booked"]
        stats["active_bookings"] = booking_data["active"]
        stats["completed_bookings"] = booking_data["completed"]
        stats["cancelled_bookings"] = booking_data["cancelled"]

        cursor.execute("""
        SELECT
        DATE_FORMAT(MIN(payment_date), '%b %Y') AS month,
        SUM(total_amount) AS revenue
        FROM payments
     WHERE payment_status = 'Paid'
     GROUP BY
        YEAR(payment_date),
        MONTH(payment_date)
        ORDER BY
        YEAR(payment_date),
        MONTH(payment_date)
        LIMIT 6
        """)

        stats["monthly_revenue"] = cursor.fetchall()

        return stats

    finally:
        cursor.close()
        connection.close()

def get_recent_bookings():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                b.booking_reference,
                g.full_name,
                r.room_number,
                b.check_in_date,
                b.check_out_date,
                b.booking_status
            FROM bookings b
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            ORDER BY b.created_at DESC
            LIMIT 5
             """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
