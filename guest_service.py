
from db import get_db_connection, close_db_connection


def add_guest(full_name, email, phone, id_proof_type,
              id_proof_number, address):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO guests
            (full_name, email, phone, id_proof_type,
             id_proof_number, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            full_name, email, phone,
            id_proof_type, id_proof_number, address
        )

        cursor.execute(query, values)
        connection.commit()
        return True

    except Exception as error:
        print("Error adding guest:", error)
        connection.rollback()
        return False

    finally:
        close_db_connection(connection, cursor)


def get_all_guests():
    connection = get_db_connection()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM guests ORDER BY guest_id DESC")
        return cursor.fetchall()

    except Exception as error:
        print("Error fetching guests:", error)
        return []

    finally:
        close_db_connection(connection, cursor)


def get_guest_by_id(guest_id):
    connection = get_db_connection()

    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM guests WHERE guest_id = %s",
            (guest_id,)
        )
        return cursor.fetchone()

    except Exception as error:
        print("Error fetching guest:", error)
        return None

    finally:
        close_db_connection(connection, cursor)


def update_guest(guest_id, full_name, email, phone,
                 id_proof_type, id_proof_number, address):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query = """
            UPDATE guests
            SET full_name = %s,
                email = %s,
                phone = %s,
                id_proof_type = %s,
                id_proof_number = %s,
                address = %s
            WHERE guest_id = %s
        """

        values = (
            full_name, email, phone,
            id_proof_type, id_proof_number,
            address, guest_id
        )

        cursor.execute(query, values)
        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error updating guest:", error)
        connection.rollback()
        return False

    finally:
        close_db_connection(connection, cursor)


def delete_guest(guest_id):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM guests WHERE guest_id = %s",
            (guest_id,)
        )
        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error deleting guest:", error)
        connection.rollback()
        return False

    finally:
        close_db_connection(connection, cursor)


def search_guests(keyword):
    connection = get_db_connection()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        search = f"%{keyword}%"

        query = """
            SELECT * FROM guests
            WHERE full_name LIKE %s
               OR email LIKE %s
               OR phone LIKE %s
            ORDER BY guest_id DESC
        """

        cursor.execute(query, (search, search, search))
        return cursor.fetchall()

    except Exception as error:
        print("Error searching guests:", error)
        return []

    finally:
        close_db_connection(connection, cursor)
