from flask import Flask, render_template, url_for, redirect, request
import psycopg

# Update to match your local Postgres configuration
dbname = "GymManagementSystem"
user = "stockmounteer"

app = Flask(__name__)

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

            cur.execute(f"SELECT email FROM member WHERE email = '{email}' AND password = '{password}'")

            # The fetchone() method returns a Tuple if the executed query returns atleast one row,
            # and returns None otherwise. If the method returns None, that means no row was found
            # that matches email and password. In this instance, we just refresh the page and make
            # the user attempt to log in again (if time permits, proper error handling should be
            # implemented here)
            if cur.fetchone() != None:
                # Redirect to the /classes for members
                return redirect(url_for('classes'))
            else:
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