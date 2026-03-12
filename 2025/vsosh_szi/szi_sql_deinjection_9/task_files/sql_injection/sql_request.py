# Все что за пределами блока для редактирования изменять не надо!
def get_users_by_id(user_id):
    import sqlite3
    conn = sqlite3.connect('/app/task_files/sql_injection/users.db')
    c = conn.cursor()
    # ДЛЯ РЕДАКТИРОВАНИЯ:
    
    query = "SELECT * FROM employees WHERE id = " + user_id
    
    c.execute(query)
    
    # КОНЕЦ БЛОКА ДЛЯ РЕДАКТИРОВАНИЯ
    users = c.fetchall()
    conn.close()
    return users
