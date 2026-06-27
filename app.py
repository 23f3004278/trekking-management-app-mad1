from flask import Flask
from models import trekker_db, User, Trek, Booking # Import your db and models

app = Flask(__name__)

# 1. Configure the database (Example for SQLite)
app.config["SECRET_KEY"] = "qazwsxertyhn-=_+mnbvcxz"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekker.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 2. Initialize the database with the app
trekker_db.init_app(app)

# 3. Create the tables
with app.app_context():
    trekker_db.create_all()
    print("Database created successfully!")

from flask import request, render_template, redirect, url_for, session # Add these imports
from werkzeug.security import generate_password_hash, check_password_hash

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get("email")
        name = request.form.get("full_name")
        password = request.form.get("password")

        user = User.query.filter_by(email = email).first()
        if user:
            print("User already exists! try logging in!")
        else: 
            new_user = User(email = email , password = generate_password_hash(password) , full_name = name , user_status = "Active" , role = "Trekker")
    
            trekker_db.session.add(new_user)
            trekker_db.session.commit()
            return redirect(url_for('login'))

    return render_template("register.html")

@app.route('/login', methods = ['GET' , 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email = email).first()

        if user and check_password_hash(user.password , password):
            session["user_id"] = user.user_id
            return redirect(url_for('dashboard'))
        else:
            print("Credentials dont match! Please try again!")
            return redirect(url_for('login'))
    
    return render_template("login.html")

