from flask import Flask
from flask import render_template, url_for
import psycopg

# Update to match your local Postgres configuration
dbname = "GymManagementSystem"
user = "stockmounteer"

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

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