# Все что за пределами блока для редактирования изменять не надо!
def get_employees_advanced(name_fragment, role_fragment, order_by):
    import sqlite3
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    # БЛОК ДЛЯ РЕДАКТИРОВАНИЯ:
    
    query = f"SELECT * FROM employees WHERE name LIKE '%{name_fragment}%' AND role LIKE '%{role_fragment}%' ORDER BY {order_by}"
    
    c.execute(query)
    
    # КОНЕЦ БЛОКА ДЛЯ РЕДАКТИРОВАНИЯ
    users = c.fetchall()
    conn.close()
    return users
