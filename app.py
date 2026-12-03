from flask import Flask, render_template, url_for, redirect, request, session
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

@app.route("/classes")
def classes():
    with psycopg.connect(f"dbname={dbname} user={user}") as conn:

        with conn.cursor() as cur:

            cur.execute("""
            SELECT fitness_class.name, description, start_time, duration_minutes, capacity, trainer.name
            FROM fitness_class
            JOIN trainer ON fitness_class.trainer_email = trainer.email
            """)

            classes = cur.fetchall()

    return render_template("classes.html", classes=classes)

# Still need to implement trainer functionality. Trainers will be able to see the classes
# they've been assigned to teach, and the members who have signed up for that class.
@app.route("/trainer")
def trainer():
    return render_template("trainer.html")

# Still need to implement staff functionality. Staff can create new accounts (both trainers
# and members), schedule new classes, and assign an instructor to the new classes.
@app.route("/staff")
def staff():
    return render_template("staff.html")