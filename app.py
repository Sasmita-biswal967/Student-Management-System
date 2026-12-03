from flask import Flask, render_template, request, redirect
import mysql.connector
import os
import time

app = Flask(__name__)

# MySQL configuration from environment variables
db_config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root123"),
    "database": os.getenv("DB_NAME", "studentdb")
}

# Connect to MySQL with retry
def get_connection():
    for attempt in range(30):
        try:
            return mysql.connector.connect(**db_config)
        except mysql.connector.Error as e:
            print(f"MySQL connection attempt {attempt + 1}: {e}")
            time.sleep(2)

    raise Exception("Could not connect to MySQL")


# Create database table
def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) NOT NULL,
            course VARCHAR(100) NOT NULL
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()


@app.route("/")
def home():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("index.html", students=students)


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    email = request.form["email"]
    course = request.form["course"]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO students (name, email, course) VALUES (%s, %s, %s)",
        (name, email, course)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM students WHERE id = %s", (id,))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect("/")

@app.route("/health")
def health():
    try:
        connection = get_connection()
        connection.close()
        return {"status": "healthy", "database": "connected"}, 200
    except Exception:
        return {"status": "unhealthy", "database": "disconnected"}, 503

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
