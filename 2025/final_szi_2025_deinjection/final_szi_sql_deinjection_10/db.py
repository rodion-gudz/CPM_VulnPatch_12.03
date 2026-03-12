import mysql.connector
from mysql.connector import Error
from mysql.connector.abstracts import MySQLConnectionAbstract
import logging
from entities import LOGGING_LEVEL, ROBOTS
import random
import string

logging.getLogger('werkzeug').disabled = True
logger = logging.getLogger(__name__)
logger.setLevel(LOGGING_LEVEL)


CONN_PARAMS = {
    "host": "127.0.0.1",
    "unix_socket": "/run/mysqld/mysqld.sock"
}

def db_init() -> str:
    db_name = ''.join([random.choice(string.ascii_lowercase) for _ in range(16)])

    logger.info(f"Подгатавливаем базу данных {db_name}")
    try:
        conn = mysql.connector.connect(**CONN_PARAMS)
        c = conn.cursor(prepared=True)

        c.execute(f"CREATE DATABASE {db_name}")
        c.execute(f"""
            CREATE TABLE IF NOT EXISTS {db_name}.robots (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                number TEXT NOT NULL,
                model TEXT NOT NULL
            )
        """)

        insert_query = f"INSERT IGNORE INTO {db_name}.robots (id, name, number, model) VALUES (%s, %s, %s, %s)"
        for r in ROBOTS:
            c.execute(insert_query, (r.id, r.name, r.number, r.model))

        conn.commit()
        conn.close()
    except Error as r:
        logger.error(f"Не удалось подготовить базу данных {r}")
    
    return db_name


def db_remove(db_name: str) -> None:
    logger.info(f"Удаляем базу данных {db_name}")
    try:
        conn = mysql.connector.connect(**CONN_PARAMS)
        c = conn.cursor()

        c.execute(f"DROP DATABASE {db_name}")
        conn.commit()
        conn.close()
    except Error as e:
        logger.error(f"Не удалось удалить базу данных: {e}")


def sql_conn(db_name: str) -> MySQLConnectionAbstract:
    conn: MySQLConnectionAbstract = None
    try:
        conn = mysql.connector.connect(database=db_name, **CONN_PARAMS)
    except Error as e:
        logger.error(f"Не удалось подключиться к базе данных: {e}")

    return conn
