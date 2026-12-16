
from db import get_db_connection, close_db_connection

connection = get_db_connection()

if connection:
    print("SUCCESS: Python is connected to MySQL!")

    cursor = connection.cursor()
    cursor.execute("SHOW TABLES;")

    print("\nTables in your database:")
    for table in cursor.fetchall():
        print(table[0])

    close_db_connection(connection, cursor)

else:
    print("Connection failed. Please check your settings.")
