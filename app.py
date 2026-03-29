from flask import Flask, render_template, request, redirect, session
import mysql.connector
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# Upload folder
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Supraja@123",
    database="foodshare"
)

cursor = db.cursor(buffered=True)

# -------------------------
# Register
# -------------------------
@app.route('/register', methods=["GET","POST"])
def register():

    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        sql = "INSERT INTO users (name,email,password) VALUES (%s,%s,%s)"
        cursor.execute(sql,(name,email,password))
        db.commit()

        return redirect('/login')

    return render_template("register.html")


# -------------------------
# Login
# -------------------------
@app.route('/login', methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form['email']
        password = request.form['password']

        sql = "SELECT * FROM users WHERE email=%s AND password=%s"
        cursor.execute(sql,(email,password))

        user = cursor.fetchone()

        if user:
            session['user_id'] = user[0]
            return redirect('/dashboard')

    return render_template("login.html")


# -------------------------
# Dashboard
# -------------------------
@app.route('/dashboard')
def dashboard():

    cursor.execute("SELECT * FROM food")
    foods = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM food")
    total_food = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    return render_template(
        "dashboard.html",
        foods=foods,
        total_food=total_food,
        total_users=total_users
    )


# -------------------------
# Add Food (WITH IMAGE)
# -------------------------
@app.route('/add', methods=["GET","POST"])
def add_food():

    if request.method == "POST":

        name = request.form['food_name']
        qty = request.form['quantity']   
        location = request.form['location']
        expiry = request.form['expiry_time']
        desc = request.form['description']
        user_id = session['user_id']

        image = request.files.get('image')

        if image and image.filename != "":
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        else:
            filename = "default.png"

        sql = """INSERT INTO food
        (food_name,quantity,location,expiry_time,description,user_id,image)
        VALUES (%s,%s,%s,%s,%s,%s,%s)"""

        cursor.execute(sql,(name,qty,location,expiry,desc,user_id,filename))
        db.commit()

        return redirect('/dashboard')

    return render_template("add_food.html")


# -------------------------
# Edit Food
# -------------------------
@app.route('/edit/<int:id>', methods=["GET","POST"])
def edit_food(id):

    if request.method == "POST":

        name = request.form['food_name']
        qty = request.form['quantity']
        location = request.form['location']
        expiry = request.form['expiry_time']
        desc = request.form['description']

        sql = """UPDATE food SET
        food_name=%s,
        quantity=%s,
        location=%s,
        expiry_time=%s,
        description=%s
        WHERE id=%s"""

        cursor.execute(sql,(name,qty,location,expiry,desc,id))
        db.commit()

        return redirect('/dashboard')

    cursor.execute("SELECT * FROM food WHERE id=%s",(id,))
    food = cursor.fetchone()

    return render_template("edit_food.html", food=food)


# -------------------------
# Delete Food
# -------------------------
@app.route('/delete/<int:id>')
def delete_food(id):

    cursor.execute("DELETE FROM food WHERE id=%s",(id,))
    db.commit()

    return redirect('/dashboard')

@app.route('/claim/<int:id>')
def claim_food(id):
    cursor = db.cursor()
    cursor.execute("UPDATE food SET claimed='Yes' WHERE id=%s", (id,))
    db.commit()
    return redirect('/dashboard')


# -------------------------
# Home Redirect
# -------------------------
@app.route("/")
def home():
    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)