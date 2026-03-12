# Все что за пределами блока для редактирования изменять не надо!
def get_employees_by_name_like(name_fragment):
    import sqlite3
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    # БЛОК ДЛЯ РЕДАКТИРОВАНИЯ:
    
    query = f"SELECT * FROM employees WHERE name LIKE '%{name_fragment}%'"
    c.execute(query)
    
    # КОНЕЦ БЛОКА ДЛЯ РЕДАКТИРОВАНИЯ
    users = c.fetchall()
    conn.close()
    return users
