from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import datetime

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
    return render_template('index.html', events=events, search_query=query)
    
###crud event
#add new event
@app.route('/event/add', methods=['GET', 'POST'])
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
                return render_template('add_events.html')
            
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
@app.route('/event/edit/<int:evCode>', methods=['GET', 'POST'])
def edit_event(evCode):
    conn = get_db_connection()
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
    return render_template('edit_events.html', event = event)

#delete
@app.route('/event/delete/<int:evCode>', methods=['POST'])
def delete_event(evCode):
    conn = get_db_connection()
    conn.execute('DELETE FROM events WHERE evCode = ?',(evCode,))
    conn.commit()
    conn.close()
    flash('Event deleted','success')
    return redirect(url_for('index'))


###crud participants
#create table for participants if not exist
def create_participants_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS participants(
            partID INTEGER PRIMARY KEY AUTOINCREMENT,
            evCode INTEGER,
            partfName TEXT NOT NULL,
            partlName TEXT NOT NULL,
            partDRate REAL NOT NULL,
            FOREIGN KEY (evCode) REFERENCES events(evCode)
        )
    ''')

    conn.commit()
    conn.close()

@app.route('/participants')
def participants():
    query = request.args.get('search', '').strip()

    conn = get_db_connection()
    if query:
        #search event name or event venue
        participants = conn.execute('''
            SELECT * FROM participants
            WHERE partfName LIKE ? OR partlName LIKE ?
            ORDER BY partlName
        ''',(f'%{query}%', f'%{query}%')).fetchall()

    else:
        participants = conn.execute("SELECT * FROM participants ORDER BY partlName").fetchall()
    conn.close()
    return render_template('participants.html', participants=participants, search_query=query)
    

#add
@app.route('/participants/add', methods=['GET', 'POST'])
def add_participants():
    if request.method == 'POST':
        # partID = request.form['partID'].strip()
        #evCode = request.form['evCode']
        partfName = request.form['partfName'].strip()
        partlName = request.form['partlName'].strip()
        partDRate = request.form['partDRate']

        if not partfName or not partlName or not partDRate:
            flash('All fields are required','error')
        else:
            try:
                partDRate = float(partDRate)
                if partDRate < 0:
                    raise ValueError("Negative number is not allowed")
            except ValueError:
                flash("Discount Rate must be >= 0",'error')
                return render_template('add_participants.html')

            conn = get_db_connection()
            conn.execute(
                'INSERT INTO participants(partfName, partlName, partDRate) VALUES(?,?,?)',
                (partfName, partlName, partDRate)
            )

            conn.commit()
            conn.close()
            
            flash('New participant added','success')
            return redirect(url_for('participants'))
    
    return render_template('add_participants.html')

#edit participant
@app.route('/participants/edit/<int:partID>', methods = ['GET', 'POST'])
def edit_participants(partID):
    conn = get_db_connection()
    participant = conn.execute('SELECT * FROM participants WHERE partID = ?',(partID,)).fetchone()

    if participant is None:
        conn.close()
        flash("Participant not found",'error')
        return redirect(url_for('participants'))

    if request.method == 'POST':
        partfName = request.form['partfName'].strip()
        partlName = request.form['partlName'].strip()
        partDRate = request.form['partDRate']

        if not partfName or not partlName or not partDRate:
            flash('All fields are required','error')
        else:
            try:
                partDRate = float(partDRate)
                if partDRate < 0:
                    raise ValueError("Negative number is not allowed",'error')
            except ValueError:
                flash("Discount Rate must be >= 0",'error')
                render_template('edit_participants.html')

            conn.execute(
                'UPDATE participants SET partfName = ?, partlName = ?, partDRate = ? WHERE partID = ?',
                (partfName,partlName,partDRate,partID)
            )

            conn.commit()
            conn.close()
            flash('Participant updated successfully','success')
            return redirect(url_for('participants'))

    return render_template('edit_participants.html', participant = participant)

#delete participant
@app.route('/participants/delete/<int:partID>', methods = ['POST'])
def delete_participants(partID):
    conn = get_db_connection()
    conn.execute(
        'DELETE FROM participants WHERE partID = ?',(partID,)
    )
    conn.commit()
    conn.close()
    flash('Participant deleted successfully','success')
    return redirect(url_for('participants'))

###registration
def create_registration_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registration(
            regCode INTEGER PRIMARY KEY AUTOINCREMENT,
            partID INTEGER,
            evCode INTEGER,
            regDate REAL NOT NULL,
            regFPaid REAL NOT NULL,
            regPMode TEXT NOT NULL,
            FOREIGN KEY (partID) REFERENCES participants(partID),
            FOREIGN KEY (evCode) REFERENCES events(evCode)
        )
    ''')

    conn.commit()
    conn.close()

@app.route('/register', methods = ['GET','POST'])
def register():
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM events ORDER BY evName').fetchall()
    participants = conn.execute('SELECT * FROM participants ORDER BY partlName').fetchall()
    conn.close()

    if request.method == 'POST':
        partID = request.form['partID']
        evCode = request.form['evCode']
        regPMode = request.form['regPMode']

        conn = get_db_connection()
        participant = conn.execute("SELECT partDRate FROM participants WHERE partID =?",(partID,)).fetchone()
        event = conn.execute("SELECT evRFee FROM events WHERE evCode = ?",(evCode,)).fetchone()

        if not participant or not event:
            flash('Invalid participant or event','error')
            conn.close()
            return render_template('register.html', events=events, participants=participants)
            
        discount_rate = participant['partDRate']
        event_fee = event['evRFee']

        
        regFPaid = event_fee - discount_rate

        regDate = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO registration (partID, evCode, regDate, regFPaid, regPMode) VALUES(?,?,?,?,?)",
            (partID, evCode, regDate, regFPaid, regPMode)
        )

        conn.commit()
        conn.close()

        flash(f'Registration successful! Amount Paid: ${regFPaid:.2f}','success')
        return redirect(url_for('registrations'))
    
    return render_template('register.html', events=events, participants=participants)


@app.route('/registrations')
def registrations():
    conn = get_db_connection()
    registrations = conn.execute('''
        SELECT r.*, p.partfName, p.partlName, e.evName
        FROM registration r
        JOIN participants p ON r.partID = p.partID
        JOIn events e ON r.evCode = e.evCode
        ORDER BY r.regDate DESC  
    ''').fetchall()

    stats = conn.execute('''
        SELECT 
            COUNT(*) as record_count,
            SUM(r.regFPaid) as total_paid,
            SUM(e.evRFee - r.regFPaid) as total_discount
        FROM registration r
        JOIN events e ON r.evCode = e.evCode
    ''').fetchone()
    conn.close()

    record_count = stats['record_count'] if stats['record_count'] else 0
    total_paid = stats['total_paid'] if stats ['total_paid'] else 0.0
    total_discount = stats['total_discount'] if stats ['total_discount'] else 0.0
    return render_template('registrations.html',
                           registrations=registrations,
                           record_count=record_count,
                           total_paid=total_paid,
                           total_discount=total_discount)

    

#initialize db and run
if __name__ == '__main__':
    create_table()
    create_participants_table()
    create_registration_table()

    app.run(debug=True)