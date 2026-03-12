import sqlite3

def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    test_data = [
        (1, 'Major Nechaev', 'Special Agent (P-3)', 'p3@facility3826.ai'),
        (2, 'Dr. Dmitry Sechenov', 'Chief Scientist', 'sechenov@facility3826.ai'),
        (3, 'Granny Zina', 'Retired Veteran', 'granny_z@village.ru'),
        (4, 'Eleanor Alpha', 'Medical AI', 'eleanor@facility3826.ai'),
    ]
    
    for row in test_data:
        c.execute(
            "INSERT OR IGNORE INTO employees (id, name, role, email) VALUES (?, ?, ?, ?)",
            row
        )
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()