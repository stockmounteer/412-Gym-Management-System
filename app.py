from flask import Flask, render_template, url_for, redirect, request, session, flash
import psycopg
import os

# Set DB_NAME and DB_USER in a .env file to match your local postgres
dbname = os.environ.get("DB_NAME")
user = os.environ.get("DB_USER")

app = Flask(__name__)
app.secret_key = "cse412projectphase3group11fall2026"

# The default home route that just renders the login form
@app.get("/")
def home_get():
    session.clear()
    return render_template("index.html")

# The POST request on the default route that logs the user in. A
# POST request happens on this route when a login is attempted.
@app.post("/")
def home_post():
    # Retrieve the email and password from user input form
    email = request.form['email']
    password = request.form['password']

    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            # Check if the user entered credentials match a member account.
            # If so, redirect to the classes page (the only page available for members)
            cur.execute(f"SELECT email, name FROM member WHERE email = '{email}' AND password = '{password}'")
            row = cur.fetchone()
            if row != None:
                # Add users email to the current session (primary key). This helps with SQL
                # queries and logged in user actions such as registering for a class.
                session['email'] = email

                return redirect(url_for('classes'))

            # Check if the user entered credentials match a trainer account.
            # If so, redirect to the trainer dashboard (the only page available for trainers)
            cur.execute(f"SELECT email FROM trainer WHERE email = '{email}' AND password = '{password}'")
            if cur.fetchone() != None:
                session['email'] = email

                return redirect(url_for('trainer'))

            # Check if the user entered credentials match a staff account.
            # If so, redirect to the staff dashboard (the only page accessible for staff)
            cur.execute(f"SELECT email FROM staff WHERE email = '{email}' AND password = '{password}'")
            if cur.fetchone() != None:
                return redirect(url_for('staff'))

        # If no matches are found, that must mean credentials are incorrect.
        # This just redirects to the home page, basically a refresh. If time
        # permits, we can add proper error handling and messages here.
        return redirect(url_for('home_get'))

@app.get("/classes")
def classes():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            cur.execute("""
            SELECT class_id, fitness_class.name, description, start_time, duration_minutes, capacity, trainer.name
            FROM fitness_class
            JOIN trainer ON fitness_class.trainer_email = trainer.email
            """)

            classes = cur.fetchall()

            cur.execute(f"SELECT class_id, status FROM registration WHERE member_email = '{session['email']}'")

            registration = cur.fetchall()

            reg_status = {}

            for reg in registration:
                reg_status[reg[0]] = reg[1]

    return render_template("classes.html", classes=classes, reg_status=reg_status)

@app.post("/classes/register")
def classes_register():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            # Check that a registration row doesn't already exist
            cur.execute(f"SELECT * FROM registration WHERE member_email = '{session['email']}' AND class_id = {request.form['class_id']}")
            row = cur.fetchone()

            if row == None:
                cur.execute("INSERT INTO registration VALUES (%s, %s, %s, CURRENT_DATE)", (session['email'], request.form['class_id'], "Registered"))
            else:
                cur.execute(f"UPDATE registration SET status = 'Registered' WHERE class_id = {request.form['class_id']} AND member_email = '{session['email']}'")
                

            cur.execute("""
            SELECT class_id, fitness_class.name, description, start_time, duration_minutes, capacity, trainer.name
            FROM fitness_class
            JOIN trainer ON fitness_class.trainer_email = trainer.email
            """)

            classes = cur.fetchall()

            cur.execute(f"SELECT class_id, status FROM registration WHERE member_email = '{session['email']}'")

            registration = cur.fetchall()

            reg_status = {}

            for reg in registration:
                reg_status[reg[0]] = reg[1]

    return render_template("classes.html", classes=classes, reg_status=reg_status)

@app.post("/classes/cancel")
def classes_cancel():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            cur.execute(f"UPDATE registration SET status = 'Canceled' WHERE class_id = {request.form['class_id']} AND member_email = '{session['email']}'")
                

            cur.execute("""
            SELECT class_id, fitness_class.name, description, start_time, duration_minutes, capacity, trainer.name
            FROM fitness_class
            JOIN trainer ON fitness_class.trainer_email = trainer.email
            """)

            classes = cur.fetchall()

            cur.execute(f"SELECT class_id, status FROM registration WHERE member_email = '{session['email']}'")

            registration = cur.fetchall()

            reg_status = {}

            for reg in registration:
                reg_status[reg[0]] = reg[1]

    return render_template("classes.html", classes=classes, reg_status=reg_status)

@app.route("/trainer")
def trainer():
    trainer_email = session.get('email')

    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            cur.execute("""
            SELECT fitness_class.name, start_time, duration_minutes, capacity,
                   COUNT(registration.member_email)
            FROM fitness_class
            LEFT JOIN registration ON registration.class_id = fitness_class.class_id
                                  AND registration.status = 'Registered'
            WHERE trainer_email = %s
            GROUP BY fitness_class.class_id
            ORDER BY start_time
            """, (trainer_email,))
            classes = cur.fetchall()

            cur.execute("""
            SELECT fitness_class.name, member.name, member.email, member.phone,
                   registration.registration_date
            FROM registration
            JOIN fitness_class ON registration.class_id = fitness_class.class_id
            JOIN member ON registration.member_email = member.email
            WHERE fitness_class.trainer_email = %s AND registration.status = 'Registered'
            ORDER BY fitness_class.start_time, member.name
            """, (trainer_email,))
            registrations = cur.fetchall()

    return render_template("trainer.html", classes=classes, registrations=registrations)

# Staff dashboard that shows all members trainers and classes
@app.route("/staff")
def staff():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            cur.execute("""
            SELECT email, name, phone, plan_name, membership_start_date, membership_status
            FROM member
            ORDER BY name
            """)

            members = cur.fetchall()

            cur.execute("SELECT email, name, phone, specialty, hire_date FROM trainer ORDER BY name")
            trainers = cur.fetchall()

            # Count only active registrations for each class
            cur.execute("""
            SELECT fitness_class.class_id, fitness_class.name, start_time, duration_minutes, capacity, trainer.name, trainer.email, COUNT(registration.member_email)
            FROM fitness_class
            JOIN trainer ON fitness_class.trainer_email = trainer.email
            LEFT JOIN registration ON registration.class_id = fitness_class.class_id AND registration.status = 'Registered'
            GROUP BY fitness_class.class_id, trainer.name, trainer.email
            ORDER BY start_time
            """)

            classes = cur.fetchall()

            cur.execute("SELECT name FROM plan ORDER BY fee")
            plans = cur.fetchall()

    return render_template("staff.html", members=members, trainers=trainers, classes=classes, plans=plans)

# Create a new member account
@app.post("/staff/members/add")
def add_member():
    try:
        with psycopg.connect(f"dbname={dbname} user={user}") as conn:

            with conn.cursor() as cur:

                cur.execute("""
                INSERT INTO member
                VALUES (%s, %s, %s, %s, %s, %s, CURRENT_DATE, 'Active')
                """, (request.form['email'], request.form['name'], request.form['password'], request.form['phone'], request.form['date_of_birth'], request.form['plan_name']))
        
        flash("Member added")
    except psycopg.IntegrityError:
        flash("A member with that email already exists")

    return redirect(url_for('staff'))

# Change a members plan or status
@app.post("/staff/members/update")
def update_member():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:
            
            cur.execute("""
            UPDATE member 
            SET plan_name = %s, membership_status = %s
            WHERE email = %s
            """, (request.form['plan_name'], request.form['membership_status'], request.form['email']))

    flash("Member updated")
    return redirect(url_for('staff'))

# Delete a member. Their registrations get deleted too (ON DELETE CASCADE)
@app.post("/staff/members/delete")
def delete_member():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM member WHERE email = %s", (request.form['email'],))

    flash("Member deleted")
    return redirect(url_for('staff'))

# Create a new trainer account
@app.post("/staff/trainers/add")
def add_trainer():
    try:
        with psycopg.connect(f"dbname={dbname} user={user}") as conn:
            with conn.cursor() as cur:
                cur.execute("""
                INSERT INTO trainer
                VALUES (%s, %s, %s, %s, %s, CURRENT_DATE)
                """, (request.form['email'], request.form['name'], request.form['password'], request.form['phone'], request.form['specialty']))

        flash("Trainer added")
    except psycopg.IntegrityError:
        flash("A trainer with that email already exists")

    return redirect(url_for('staff'))

# Schedule a new class and assign an instructor
@app.post("/staff/classes/add")
def add_class():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:
        with conn.cursor() as cur:
            # class_id isnt auto generated so just use the next number
            cur.execute("SELECT COALESCE(MAX(class_id), 0) + 1 FROM fitness_class")
            class_id = cur.fetchone()[0]

            cur.execute("""
            INSERT INTO fitness_class
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (class_id, request.form['name'], request.form['description'], request.form['start_time'], request.form['duration_minutes'], request.form['capacity'], request.form['trainer_email']))

    flash("Class scheduled")

    return redirect(url_for('staff'))

# Assign a different instructor to a class
@app.post("/staff/classes/update")
def update_class():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE fitness_class SET trainer_email = %s WHERE class_id = %s", (request.form['trainer_email'], request.form['class_id']))

    flash("Instructor updated")
    return redirect(url_for('staff'))

# Delete a class. Registrations for it get deleted too
@app.post("/staff/classes/delete")
def delete_class():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM fitness_class WHERE class_id = %s", (request.form['class_id'],))

    flash("Class deleted")

    return redirect(url_for('staff'))