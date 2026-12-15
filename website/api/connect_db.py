from os import environ
import mariadb
from rich import print
import warnings

warnings.filterwarnings("ignore", category=SyntaxWarning)


def connect_to_database():
    "Connect to the Mariadb server and Database"

    try:
        conn: mariadb.Connection = mariadb.connect(
            user="study_p",
            password=f"{environ['DB_PASSWORD']}",
            host="localhost",
            port=3306,
            database="study_p",
        )

        # cursor = conn.cursor()
        # cursor.execute("SELECT * FROM pornhub")
        # print(cursor.fetchall())
        return conn

    except Exception as e:
        print(e)
        exit(1)


if __name__ == "__main__":
    ...
