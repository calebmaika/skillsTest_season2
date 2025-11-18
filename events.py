import sqlite3

def create_table():
    #connect database
    conn = sqlite3.connect('events.db')
    #creates cursor from database
    cursor =conn.cursor()

    #create table if not exists
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        evCode INTEGER PRIMARY KEY AUTOINCREMENT,
        evName TEXT,
        )
    ''')