
from db import get_db_connection, close_db_connection


def add_hotel_room(room_number, room_type, price_per_night, capacity, description=""):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO rooms
            (room_number, room_type, price_per_night, capacity, description)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (room_number, room_type, price_per_night, capacity, description)

        cursor.execute(query, values)
        connection.commit()

        return True

    except Exception as error:
        print("Error adding room:", error)
        connection.rollback()
        return False

    finally:
        close_db_connection(connection, cursor)


def get_all_rooms():
    connection = get_db_connection()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM rooms ORDER BY room_id DESC")
        return cursor.fetchall()

    except Exception as error:
        print("Error fetching rooms:", error)
        return []

    finally:
        close_db_connection(connection, cursor)


def view_occupied_rooms():
    connection = get_db_connection()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM rooms WHERE status = 'Occupied'")
        return cursor.fetchall()

    except Exception as error:
        print("Error fetching occupied rooms:", error)
        return []

    finally:
        close_db_connection(connection, cursor)


def get_room_by_id(room_id):
    connection = get_db_connection()

    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM rooms WHERE room_id = %s", (room_id,))
        return cursor.fetchone()

    except Exception as error:
        print("Error fetching room:", error)
        return None

    finally:
        close_db_connection(connection, cursor)


def update_room(room_id, room_number, room_type, price_per_night,
                capacity, status, description=""):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query = """
            UPDATE rooms
            SET room_number = %s,
                room_type = %s,
                price_per_night = %s,
                capacity = %s,
                status = %s,
                description = %s
            WHERE room_id = %s
        """

        values = (
            room_number, room_type, price_per_night,
            capacity, status, description, room_id
        )

        cursor.execute(query, values)
        connection.commit()

        return cursor.rowcount > 0

    except Exception as error:
        print("Error updating room:", error)
        connection.rollback()
        return False

    finally:
        close_db_connection(connection, cursor)


def delete_room(room_id):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute("DELETE FROM rooms WHERE room_id = %s", (room_id,))
        connection.commit()

        return cursor.rowcount > 0

    except Exception as error:
        print("Error deleting room:", error)
        connection.rollback()
        return False

    finally:
        close_db_connection(connection, cursor)
