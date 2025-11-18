from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'maika'

DATABASE = 'events.db'

#create table if not exist
def create_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            evCode INTEGER PRIMARY KEY AUTOINCREMENT,
            evName TEXT NOT NULL,
            evDate DATE NOT NULL,
            evVenue TEXT NOT NULL,
            evRFee REAL NOT NULL
        )
    ''')

    conn.commit()#save changes
    conn.close()#close the connection

#db connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    query = request.args.get('search', '').strip()

    conn = get_db_connection()
    if query:
        #search event name or event venue
        events = conn.execute('''
            SELECT * FROM events
            WHERE evName LIKE ? OR evVenue LIKE ?
            ORDER BY evDate
        ''',(f'%{query}%', f'%{query}%')).fetchall()

    else:
        events = conn.execute("SELECT * FROM events ORDER BY evDate").fetchall()
    conn.close()
    return render_template('index.html', events=events, search_query = query)
    

#add new event
@app.route('/add', methods=['GET', 'POST'])
def add_event():
    if request.method == 'POST':
        evName = request.form['evName'].strip()
        evDate = request.form['evDate']
        evVenue = request.form['evVenue'].strip()
        evRFee = request.form['evRFee']

        #validtaion
        if not evName or not evDate or not evVenue or not evRFee:
            flash('All fields are required', 'error')
        else:
            try:
                evRFee = float(evRFee)
                if evRFee < 0:
                    raise ValueError("Negative number is not allowed")
            except ValueError:
                flash('Registration fee must be a valid number >= 0', 'error')
                return render_template('add_event.html')
            
            conn = get_db_connection()
            conn.execute(
                'INSERT INTO events (evName, evDate, evVenue, evRFee) VALUES (?, ?, ?, ?)',
                (evName, evDate, evVenue, evRFee)
            )

            conn.commit()
            conn.close()

            flash('Event added successfully!', 'success')
            return redirect(url_for('index'))

    return render_template('add_events.html')

#edit
@app.route('/edit/<int:evCode>', methods=['GET', 'POST'])
def edit_event(evCode):
    conn = get_db_connection
    event = conn.execute('SELECT * FROM events WHERE evCode = ?',(evCode,)).fetchone()
    if event is None:
        conn.close()
        flash('Event not found','error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        evName = request.form['evName'].strip()
        evDate = request.form['evDate']
        evVenue = request.form['evVenue'].strip()
        evRFee = request.form['evRFee']

        if not evName or not evDate or not evVenue or not evRFee:
            flash('All fields are requried','error')
        else:
            try:
                evRFee = float(evRFee)
                if evRFee < 0:
                    raise ValueError("Negativev number is not allowed")
            except ValueError:
                flash('Registration fee must be valid number >= 0','error')
                return render_template('edit_event.html',event = event)

            conn.execute(
                'UPDATE events SET evName = ?, evDate = ?, evVenue = ?, evRFee = ? WHERE evCode = ?',
                (evName, evDate, evVenue, evRFee, evCode)
            )

            conn.commit()
            conn.close()
            flash('Event updated successfully!','success')
            return redirect(url_for('index'))

    conn.close()
    return render_template('edit_event.html', event = event)

#delete
@app.route('/delete/<int:evCode>', methods=['POST'])
def delete_event(evCode):
    conn = get_db_connection()
    conn.execute('DELETE FROM events WHERE evCode = ?',(evCode,))
    conn.commit()
    conn.close()
    flash('Event deleted','success')
    return redirect(url_for('index'))

#initialize db and run
if __name__ == '__main__':
    create_table()

    app.run(debug=True)