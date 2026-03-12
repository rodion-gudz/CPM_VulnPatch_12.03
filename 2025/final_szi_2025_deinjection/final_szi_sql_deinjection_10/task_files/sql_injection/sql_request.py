from mysql.connector.abstracts import MySQLConnectionAbstract
# Все что за пределами блока для редактирования изменять не надо!

def get_robots(conn: MySQLConnectionAbstract, name: str, order_by: str) -> list[tuple]:
    # БЛОК ДЛЯ РЕДАКТИРОВАНИЯ:
    c = conn.cursor()
    
    query = f"SELECT * FROM robots WHERE name LIKE '%{name}%' ORDER BY {order_by}"
    
    c.execute(query)

    # КОНЕЦ БЛОКА ДЛЯ РЕДАКТИРОВАНИЯ
    users = c.fetchall()
    conn.close()
    return users
