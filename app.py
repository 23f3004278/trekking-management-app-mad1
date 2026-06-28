from flask import Flask
from models import trekker_db, User, Trek, Booking # Import your db and models
from flask import request, render_template, redirect, url_for, session # Add these imports
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)

app.config["SECRET_KEY"] = "qazwsxertyhn-=_+mnbvcxz"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekker.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 2. Initialize the database with the app
trekker_db.init_app(app)

# 3. Create the tables
with app.app_context():
    trekker_db.create_all()
    admin = User.query.filter_by(email ="admin@trekker.com").first()

    if admin is None:
        admin = User(
            email="admin@trekker.com",
            password=generate_password_hash("admin123"),
            full_name="Administrator",
            role="admin",
            user_status="active"
        )

        trekker_db.session.add(admin)
        trekker_db.session.commit()
    staff = User.query.filter_by(email ="staff@trekker.com").first()

    if staff is None:
        staff = User(
            email="staff@trekker.com",
            password=generate_password_hash("staff123"),
            full_name="Sample Staff",
            role="trek staff",
            user_status="active"
        )

        trekker_db.session.add(staff)
        trekker_db.session.commit()
    print("Database created successfully!")

@app.route("/")
def home():
    return redirect(url_for("register"))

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
            new_user = User(email = email , password = generate_password_hash(password) , full_name = name , user_status = "active" , role = "trekker")
    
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

@app.route('/dashboard', methods = ['GET'])
def dashboard():
    if "user_id" not in session:
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role
        if role == "admin":
            return redirect(url_for('admin_dashboard'))
        elif role == "trek staff":
            return redirect(url_for('staff_dashboard'))
        else:
            return redirect(url_for('trekker_dashboard'))

@app.route('/admin_dashboard', methods = ['GET'])
def admin_dashboard():
        if "user_id" not in session:
            return redirect(url_for('login'))
        else:
            user_id = session["user_id"]
            user = User.query.get(user_id)
            role = user.role
            if role == "admin":
                return render_template("admin_dashboard.html", user=user)
            else:
                return redirect(url_for('login'))

@app.route('/staff_dashboard', methods = ['GET'])
def staff_dashboard():
        if "user_id" not in session:
            return redirect(url_for('login'))
        else:
            user_id = session["user_id"]
            user = User.query.get(user_id)
            role = user.role
            if role == "trek staff":
                return render_template("staff_dashboard.html", user=user)
            else:
                return redirect(url_for('login'))
            
@app.route('/trekker_dashboard', methods = ['GET'])
def trekker_dashboard():
        if "user_id" not in session:
            return redirect(url_for('login'))
        else:
            user_id = session["user_id"]
            user = User.query.get(user_id)
            role = user.role
            if role == "trekker":
                return render_template("trekker_dashboard.html", user=user)
            else:
                return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop("user_id", None)
    return redirect(url_for('login'))



if __name__ == "__main__":
    app.run(debug=True)