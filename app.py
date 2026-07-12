from flask import Flask
from models import trekker_db, User, Trek, Booking 
from flask import request, render_template, redirect, url_for, session 
from flask import flash
from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)

app.config["SECRET_KEY"] = "qazwsxertyhn-=_+mnbvcxz"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekker.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

trekker_db.init_app(app)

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
            full_name="Default Trek Staff",
            role="trek staff",
            user_status="active"
        )

        trekker_db.session.add(staff)
        trekker_db.session.commit()
    print("Database created successfully!")

@app.route("/")
def home():
    return render_template("home.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        role = request.form.get("role")
        email = request.form.get("email")
        name = request.form.get("full_name")
        password = request.form.get("password")

        if not email or not email.strip():
            flash("Email can't be empty!", "danger")
            return redirect(url_for("register"))

        user = User.query.filter_by(email=email).first()

        if user:
            flash("User already exists!", "danger")
            return redirect(url_for("register"))

        elif not name or len(name.strip()) < 3:
            flash("Name must have at least 3 characters!", "danger")
            return redirect(url_for("register"))

        elif not password or len(password.strip()) < 8:
            flash("Password must have at least 8 characters!", "danger")
            return redirect(url_for("register"))

        elif role != "trekker" and role != "trek staff":
            flash("Role not defined!", "danger")
            return redirect(url_for("register"))

        elif role == "trekker":
            new_user = User(
                email=email,
                password=generate_password_hash(password),
                full_name=name,
                user_status="active",
                role="trekker"
            )
            trekker_db.session.add(new_user)
            trekker_db.session.commit()

            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))

        elif role == "trek staff":
            new_user = User(
                email=email,
                password=generate_password_hash(password),
                full_name=name,
                user_status="pending",
                role="trek staff"
            )
            trekker_db.session.add(new_user)
            trekker_db.session.commit()

            flash("Registration successful! Awaiting admin approval.", "success")
            return redirect(url_for("login"))

    return render_template("register.html")


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not email.strip():
            flash("Email can't be empty!", "danger")
            return redirect(url_for("login"))

        elif not password or len(password.strip()) < 8:
            flash("Password must contain at least 8 characters!", "danger")
            return redirect(url_for("login"))

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            if user.role == "admin":
                session["user_id"] = user.user_id
                return redirect(url_for("dashboard"))

            elif (
                (user.role == "trekker" and user.user_status == "active")
                or
                (user.role == "trek staff" and user.user_status == "active")
            ):
                session["user_id"] = user.user_id
                return redirect(url_for("dashboard"))

            elif user.role == "trek staff" and user.user_status == "pending":
                flash("Your account is awaiting admin approval!", "warning")
                return redirect(url_for("login"))

            elif user.user_status == "inactive":
                flash("Your account has been deactivated!", "warning")
                return redirect(url_for("login"))

            elif user.user_status == "blacklisted":
                flash("Your account has been blacklisted!", "danger")
                return redirect(url_for("login"))

        else:
            flash("Invalid email or password!", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route('/dashboard', methods=['GET'])
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role == "admin":
            return redirect(url_for("admin_dashboard"))
        elif role == "trek staff":
            return redirect(url_for("staff_dashboard"))
        else:
            return redirect(url_for("trekker_dashboard"))


@app.route('/admin_dashboard', methods=['GET'])
def admin_dashboard():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))

    user_id = session["user_id"]
    user = User.query.get(user_id)

    if user.role != "admin":
        flash("Unauthorized access!", "danger")
        return redirect(url_for("login"))

    total_treks = Trek.query.count()
    total_staff = User.query.filter_by(role="trek staff").count()
    total_trekkers = User.query.filter_by(role="trekker").count()
    total_bookings = Booking.query.count()

    active_staff = User.query.filter_by(
        role="trek staff",
        user_status="active"
    ).count()

    active_trekkers = User.query.filter_by(
        role="trekker",
        user_status="active"
    ).count()

    active_users = active_staff + active_trekkers

    return render_template(
        "admin_dashboard.html",
        user=user,
        total_treks=total_treks,
        total_staff=total_staff,
        total_trekkers=total_trekkers,
        total_bookings=total_bookings,
        active_users=active_users
    )


@app.route('/staff_dashboard', methods=['GET'])
def staff_dashboard():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for('login'))

    user_id = session["user_id"]
    user = User.query.get(user_id)

    if user.role != "trek staff":
        flash("Unauthorized access!", "danger")
        return redirect(url_for('login'))

    assigned_treks = Trek.query.filter_by(staff_id=user_id).count()

    registered_trekkers = Booking.query.join(Trek).filter(
        Trek.staff_id == user_id,
        Booking.booking_status == "booked"
    ).count()

    treks = Trek.query.filter_by(staff_id=user_id).all()

    labels = []
    counts = []

    for trek in treks:
        labels.append(trek.name)
        counts.append(
            Booking.query.filter_by(
                trek_id=trek.trek_id,
                booking_status="booked"
            ).count()
        )

    return render_template(
        "staff_dashboard.html",
        user=user,
        assigned_treks=assigned_treks,
        registered_trekkers=registered_trekkers,
        labels=labels,
        counts=counts
    )


@app.route('/trekker_dashboard', methods=['GET'])
def trekker_dashboard():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for('login'))

    user_id = session["user_id"]
    user = User.query.get(user_id)

    if user.role != "trekker":
        flash("Unauthorized access!", "danger")
        return redirect(url_for('login'))

    booked = Booking.query.filter_by(
        user_id=user_id,
        booking_status="booked"
    ).count()

    cancelled = Booking.query.filter_by(
        user_id=user_id,
        booking_status="cancelled"
    ).count()

    return render_template(
        "trekker_dashboard.html",
        user=user,
        booked=booked,
        cancelled=cancelled
    )


@app.route('/logout')
def logout():
    session.pop("user_id", None)
    flash("Logged out successfully.", "success")
    return redirect(url_for('login'))


def validate_trek_status(start_date, end_date, trek_status):
    today = date.today()

    if today < start_date:
        if trek_status != "open" and trek_status != "closed":
            return "Invalid status is selected!"
        return None

    if start_date <= today <= end_date:
        if trek_status != "ongoing" and trek_status != "closed":
            return "Invalid status is selected!"
        return None

    if today > end_date and trek_status != "completed":
        return "Invalid status is selected!"

    return None


@app.route("/create_trek", methods=["GET", "POST"])
def create_trek():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Unauthorized access!", "danger")
            return redirect(url_for('login'))

        else:
            if request.method == "POST":

                name = request.form.get("name")

                try:
                    duration = int(request.form.get("duration"))
                    cost = int(request.form.get("cost"))
                    available_slot = int(request.form.get("available_slot"))
                    staff_id = int(request.form.get("staff_id"))
                except ValueError:
                    flash("Invalid numeric input.", "danger")
                    return redirect(url_for("create_trek"))

                difficulty_level = request.form.get("difficulty_level")
                location = request.form.get("location")
                trek_status = request.form.get("trek_status")

                start_date = datetime.strptime(
                    request.form.get("start_date"),
                    "%Y-%m-%d"
                ).date()

                end_date = datetime.strptime(
                    request.form.get("end_date"),
                    "%Y-%m-%d"
                ).date()

                if not name or not name.strip():
                    flash("Name can't be empty!", "danger")
                    return redirect(url_for("create_trek"))

                elif duration < 1:
                    flash("Duration must be at least 1 day!", "danger")
                    return redirect(url_for("create_trek"))

                elif cost < 1:
                    flash("Cost must be greater than zero!", "danger")
                    return redirect(url_for("create_trek"))

                elif available_slot < 1:
                    flash("Available slots must be at least 1!", "danger")
                    return redirect(url_for("create_trek"))

                elif not location or len(location.strip()) < 3:
                    flash("Location must contain at least 3 characters.", "danger")
                    return redirect(url_for("create_trek"))

                elif not staff_id:
                    flash("The trek must have an assigned staff member!", "danger")
                    return redirect(url_for("create_trek"))

                elif difficulty_level not in ["easy", "medium", "hard"]:
                    flash("Difficulty level not valid!", "danger")
                    return redirect(url_for("create_trek"))

                elif start_date > end_date:
                    flash("Start date cannot be after end date.", "danger")
                    return redirect(url_for("create_trek"))
                
                expected_duration = (end_date - start_date).days + 1

                if expected_duration != duration:
                    flash("Duration must match the selected start and end dates.", "danger")
                    return redirect(url_for("create_trek"))

                error = validate_trek_status(start_date, end_date, trek_status)
                if error:
                    flash(error, "danger")
                    return redirect(url_for("create_trek"))

                new_trek = Trek(
                    name=name,
                    duration=duration,
                    cost=cost,
                    available_slot=available_slot,
                    staff_id=staff_id,
                    difficulty_level=difficulty_level,
                    location=location,
                    trek_status=trek_status,
                    start_date=start_date,
                    end_date=end_date
                )

                trekker_db.session.add(new_trek)
                trekker_db.session.commit()

                flash("Trek created successfully!", "success")
                return redirect(url_for("view_treks"))

    staff = User.query.filter_by(role="trek staff", user_status="active").all()
    return render_template("create_trek.html", staff=staff)

@app.route("/view_treks", methods=["GET"])
def view_treks():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    user_id = session["user_id"]
    user = User.query.get(user_id)

    if user.role != "admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    else:
        keyword = request.args.get("search")
        if not keyword or keyword.strip() == "":
            treks = Trek.query.all()
        elif keyword.isdigit():
            treks = Trek.query.filter_by(trek_id=int(keyword)).all()
        else:
            treks = Trek.query.filter_by(name=keyword).all()

        return render_template("view_treks.html", treks=treks)


@app.route("/edit_trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin" and role != "trek staff":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trek = Trek.query.get(trek_id)

            if trek is None:
                flash("Trek not found!", "danger")
                if role == "admin":
                    return redirect(url_for('view_treks'))
                elif role == "trek staff":
                    return redirect(url_for('view_my_treks'))

            if request.method == "GET" and role == "admin":
                staff = User.query.filter_by(
                    role="trek staff",
                    user_status="active"
                ).all()
                return render_template(
                    'edit_trek.html',
                    trek=trek,
                    staff=staff,
                    user=user
                )

            elif request.method == "GET" and role == "trek staff":
                if trek.staff_id == user_id:
                    return render_template(
                        'edit_trek.html',
                        trek=trek,
                        user=user
                    )
                else:
                    flash("You are not assigned to this trek!", "danger")
                    return redirect(url_for('view_my_treks'))

            elif request.method == "POST" and role == "admin":
                name = request.form.get("name")

                try:
                    duration = int(request.form.get("duration"))
                    cost = int(request.form.get("cost"))
                    available_slot = int(request.form.get("available_slot"))
                    staff_id = int(request.form.get("staff_id"))
                except ValueError:
                    flash("Invalid numeric input.", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                difficulty_level = request.form.get("difficulty_level")
                location = request.form.get("location")
                trek_status = request.form.get("trek_status")

                start_date = datetime.strptime(
                    request.form.get("start_date"),
                    "%Y-%m-%d"
                ).date()

                end_date = datetime.strptime(
                    request.form.get("end_date"),
                    "%Y-%m-%d"
                ).date()

                if not name or len(name.strip()) < 3:
                    flash("Name can't be empty!", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                elif duration < 1:
                    flash("Duration must be at least 1 day!", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                elif cost < 1:
                    flash("Cost must be at least 1 unit!", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                elif available_slot < 1:
                    flash("Available slots must be at least 1!", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                elif not location or len(location.strip()) < 3:
                    flash("Location must contain at least 3 characters.", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                elif not staff_id:
                    flash("The trek must have an assigned staff!", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                elif difficulty_level not in ["easy", "medium", "hard"]:
                    flash("Difficulty level not valid!", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                if start_date > end_date:
                    flash("Start date cannot be after end date.", "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))
                
                expected_duration = (end_date - start_date).days + 1

                if expected_duration != duration:
                    flash("Duration must match the selected start and end dates.", "danger")
                    return redirect(url_for("create_trek"))

                error = validate_trek_status(
                    start_date,
                    end_date,
                    trek_status
                )

                if error:
                    flash(error, "danger")
                    return redirect(url_for("edit_trek", trek_id=trek_id))

                trek.name = name
                trek.duration = duration
                trek.cost = cost
                trek.available_slot = available_slot
                trek.staff_id = staff_id
                trek.difficulty_level = difficulty_level
                trek.location = location
                trek.trek_status = trek_status
                trek.start_date = start_date
                trek.end_date = end_date

                trekker_db.session.commit()
                flash("Trek updated successfully!", "success")
                return redirect(url_for("view_treks"))

            elif request.method == "POST" and role == "trek staff":
                if trek.staff_id == user_id:

                    try:
                        available_slot = int(
                            request.form.get("available_slot")
                        )
                    except ValueError:
                        flash("Invalid numeric input.", "danger")
                        return redirect(url_for("edit_trek", trek_id=trek_id))

                    trek_status = request.form.get("trek_status")

                    if available_slot < 1:
                        flash("Available slots must be at least 1!", "danger")
                        return redirect(url_for("edit_trek", trek_id=trek_id))

                    error = validate_trek_status(
                        trek.start_date,
                        trek.end_date,
                        trek_status
                    )

                    if error:
                        flash(error, "danger")
                        return redirect(url_for("edit_trek", trek_id=trek_id))

                    trek.available_slot = available_slot
                    trek.trek_status = trek_status

                    trekker_db.session.commit()
                    flash("Trek updated successfully!", "success")
                    return redirect(url_for('view_my_treks'))

                else:
                    flash("You are not assigned to this trek!", "danger")
                    return redirect(url_for('view_my_treks'))


@app.route("/delete_trek/<int:trek_id>", methods=["GET"])
def delete_trek(trek_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)

        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for('login'))

        elif user.role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))

        else:
            trek = Trek.query.get(trek_id)

            if trek is None:
                flash("Trek not found!", "danger")
                return redirect(url_for('view_treks'))

            trekker_db.session.delete(trek)
            trekker_db.session.commit()

            flash("Trek deleted successfully!", "success")
            return redirect(url_for('view_treks'))


@app.route("/view_staff", methods=["GET"])
def view_staff():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)

        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for('login'))

        if user.role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            name = request.args.get("name")
            user_status = request.args.get("user_status")

            staff = User.query.filter_by(role="trek staff")

            if name:
                staff = staff.filter_by(full_name=name)

            if user_status:
                staff = staff.filter_by(user_status=user_status)

            staff = staff.all()

        return render_template('view_staff.html', staff=staff)


@app.route("/delete_staff/<int:staff_id>", methods=["GET"])
def delete_staff(staff_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))

        else:
            staff = User.query.get(staff_id)

            if staff is None:
                flash("Staff not found!", "danger")
                return redirect(url_for('view_staff'))

            else:
                if staff.email == "staff@trekker.com":
                    flash("Default staff can't be deleted.", "danger")
                    return redirect(url_for("view_staff"))

                else:
                    treks = Trek.query.filter_by(staff_id=staff_id).all()

                    if not treks:
                        trekker_db.session.delete(staff)
                        trekker_db.session.commit()

                        flash("Staff deleted successfully!", "success")
                        return redirect(url_for('view_staff'))

                    else:
                        default_staff = User.query.filter_by(
                            email="staff@trekker.com"
                        ).first()

                        for trek in treks:
                            trek.staff = default_staff

                        trekker_db.session.delete(staff)
                        trekker_db.session.commit()

                        flash(
                            "Staff deleted. Assigned treks transferred to default staff.",
                            "success"
                        )
                        return redirect(url_for('view_staff'))

@app.route("/edit_staff/<int:staff_id>", methods=["GET", "POST"])
def edit_staff(staff_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            staff = User.query.get(staff_id)

            if staff is None:
                flash("Staff not found!", "danger")
                return redirect(url_for("view_staff"))

            elif staff.email == "staff@trekker.com":
                flash("Default staff can't be edited.", "danger")
                return redirect(url_for("view_staff"))

            elif request.method == "GET":
                return render_template('edit_staff.html', staff=staff)

            elif request.method == "POST":
                full_name = request.form.get("full_name")
                email = request.form.get("email")
                user_status = request.form.get("user_status")

                if not email or not email.strip():
                    flash("Email cannot be empty.", "danger")
                    return redirect(url_for("edit_staff", staff_id=staff_id))

                existing_user = User.query.filter_by(email=email).first()
                if existing_user and existing_user.user_id != staff.user_id:
                    flash("Email already exists!", "danger")
                    return redirect(url_for("edit_staff", staff_id=staff_id))

                if not full_name or len(full_name.strip()) < 3:
                    flash("Name cannot be empty!", "danger")
                    return redirect(url_for("edit_staff", staff_id=staff_id))

                if user_status not in ["active", "inactive", "blacklisted"]:
                    flash("User status not valid!", "danger")
                    return redirect(url_for("edit_staff", staff_id=staff_id))

                staff.full_name = full_name
                staff.email = email
                staff.user_status = user_status

                trekker_db.session.commit()

                flash("Staff updated successfully!", "success")
                return redirect(url_for("view_staff"))


@app.route("/view_users", methods=["GET"])
def view_users():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            keyword = request.args.get("search")

            if not keyword or keyword.strip() == "":
                trekkers = User.query.filter_by(role="trekker").all()
            elif keyword.isdigit():
                trekkers = User.query.filter_by(
                    role="trekker",
                    user_id=int(keyword)
                ).all()
            else:
                trekkers = User.query.filter_by(
                    role="trekker",
                    full_name=keyword
                ).all()

        return render_template('view_users.html', trekkers=trekkers)


@app.route("/deactivate_trekker/<int:trekker_id>", methods=["GET"])
def deactivate_trekker(trekker_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trekker = User.query.get(trekker_id)

            if trekker is None or trekker.role != "trekker":
                flash("Trekker not found!", "danger")
                return redirect(url_for("view_users"))

            trekker.user_status = "inactive"
            trekker_db.session.commit()

            flash("Trekker deactivated successfully!", "success")
            return redirect(url_for("view_users"))


@app.route("/activate_trekker/<int:trekker_id>", methods=["GET"])
def activate_trekker(trekker_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trekker = User.query.get(trekker_id)

            if trekker is None or trekker.role != "trekker":
                flash("Trekker not found!", "danger")
                return redirect(url_for("view_users"))

            trekker.user_status = "active"
            trekker_db.session.commit()

            flash("Trekker activated successfully!", "success")
            return redirect(url_for("view_users"))


@app.route("/blacklist_trekker/<int:trekker_id>", methods=["GET"])
def blacklist_trekker(trekker_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trekker = User.query.get(trekker_id)

            if trekker is None or trekker.role != "trekker":
                flash("Trekker not found!", "danger")
                return redirect(url_for("view_users"))

            trekker.user_status = "blacklisted"
            trekker_db.session.commit()

            flash("Trekker blacklisted successfully!", "success")
            return redirect(url_for("view_users"))


@app.route("/assign_staff/<int:trek_id>", methods=["GET", "POST"])
def assign_staff(trek_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trek = Trek.query.get(trek_id)

            if trek is None:
                flash("Trek not found!", "danger")
                return redirect(url_for("view_treks"))

            else:
                if request.method == "GET":
                    staff = User.query.filter_by(
                        role="trek staff",
                        user_status="active"
                    ).all()

                    return render_template(
                        "assign_staff.html",
                        trek=trek,
                        staff=staff
                    )

                elif request.method == "POST":
                    assigned_staff = request.form.get("assigned_staff")

                    trek.staff_id = int(assigned_staff)

                    trekker_db.session.commit()

                    flash("Staff assigned successfully!", "success")
                    return redirect(url_for('view_treks'))


@app.route("/view_all_bookings", methods=["GET"])
def view_all_bookings():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)

        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))

        if user.role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))

        else:
            query = Booking.query.join(Trek).join(User)

            trek_name = request.args.get("trek_name")
            trekker_name = request.args.get("trekker_name")
            booking_status = request.args.get("booking_status")
            payment_status = request.args.get("payment_status")
            trek_status = request.args.get("trek_status")

            if trek_name:
                query = query.filter(Trek.name == trek_name)

            if trekker_name:
                query = query.filter(User.full_name == trekker_name)

            if booking_status:
                query = query.filter(Booking.booking_status == booking_status)

            if payment_status:
                query = query.filter(Booking.payment_status == payment_status)

            if trek_status:
                query = query.filter(Trek.trek_status == trek_status)

            bookings = query.all()

            return render_template(
                'view_all_bookings.html',
                bookings=bookings
            )

@app.route("/trek_booking_history/<int:trek_id>", methods=["GET"])
def trek_booking_history(trek_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trek = Trek.query.get(trek_id)

            if trek is None:
                flash("Trek not found!", "danger")
                return redirect(url_for('view_treks'))
            else:
                bookings = Booking.query.filter_by(trek_id=trek_id).all()

                return render_template(
                    "trek_booking_history.html",
                    bookings=bookings,
                    trek=trek
                )


@app.route("/view_my_treks", methods=["GET"])
def view_my_treks():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "trek staff":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            treks = Trek.query.filter_by(staff_id=user_id).all()

            return render_template(
                'view_my_treks.html',
                treks=treks
            )


@app.route("/trekkers_registered/<int:trek_id>", methods=["GET"])
def trekkers_registered(trek_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "trek staff":
            flash("Access denied!", "danger")
            return redirect(url_for('login'))
        else:
            trek = Trek.query.get(trek_id)

            if trek is None:
                flash("Trek not found!", "danger")
                return redirect(url_for('view_my_treks'))

            elif trek.staff_id == user_id:
                trekkers = Booking.query.join(User).filter(
                    Booking.trek_id == trek_id
                ).all()

                return render_template(
                    'trekkers_registered.html',
                    trekkers=trekkers
                )

            else:
                flash("You are not assigned to this trek!", "danger")
                return redirect(url_for('view_my_treks'))


@app.route("/edit_profile", methods=["GET", "POST"])
def edit_profile():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)

        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))

        if user.role != "trekker":
            flash("Access denied!", "danger")
            return redirect(url_for("login"))

        else:
            if request.method == "GET":
                return render_template(
                    'edit_profile.html',
                    user=user
                )

            elif request.method == "POST":
                full_name = request.form.get("full_name")
                email = request.form.get("email")

                if not email or not email.strip():
                    flash("Email cannot be empty.", "danger")
                    return redirect(url_for("edit_profile"))

                existing_user = User.query.filter_by(email=email).first()

                if existing_user and existing_user.user_id != user.user_id:
                    flash("Email already exists.", "danger")
                    return redirect(url_for("edit_profile"))

                if not full_name or len(full_name.strip()) < 3:
                    flash("Name cannot be empty!", "danger")
                    return redirect(url_for("edit_profile"))

                user.email = email
                user.full_name = full_name

                trekker_db.session.commit()

                flash("Profile updated successfully!", "success")
                return redirect(url_for('trekker_dashboard'))


@app.route("/view_available_treks", methods=["GET"])
def view_available_treks():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)

        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))

        if user.role != "trekker":
            flash("Access denied!", "danger")
            return redirect(url_for("login"))

        else:
            name = request.args.get("name")
            location = request.args.get("location")
            difficulty = request.args.get("difficulty")

            query = Trek.query.filter(
                Trek.trek_status == "open",
                Trek.start_date >= date.today()
            )

            if name:
                query = query.filter(Trek.name == name)

            if location:
                query = query.filter(Trek.location == location)

            if difficulty:
                query = query.filter(Trek.difficulty_level == difficulty)

            treks = query.all()

            return render_template(
                'view_available_treks.html',
                treks=treks
            )


@app.route("/book_trek/<int:trek_id>", methods=["POST"])
def book_trek(trek_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)

        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))

        if user.role != "trekker":
            flash("Access denied!", "danger")
            return redirect(url_for("login"))

        trek = Trek.query.get(trek_id)

        if trek is None:
            flash("Trek not found!", "danger")
            return redirect(url_for('view_available_treks'))

        booking = Booking.query.filter(
            Booking.trek_id == trek_id,
            Booking.user_id == user_id,
            Booking.booking_status == "booked"
        ).first()

        if trek.trek_status != "open":
            flash("This trek is no longer accepting bookings!", "danger")
            return redirect(url_for("view_available_treks"))

        elif trek.start_date <= date.today():
            flash("This trek has already started.", "danger")
            return redirect(url_for("view_available_treks"))

        elif trek.available_slot <= 0:
            flash("This trek is fully booked!", "danger")
            return redirect(url_for("view_available_treks"))

        elif booking:
            flash("You have already booked this trek!", "warning")
            return redirect(url_for("view_available_treks"))

        elif user.user_status != "active":
            flash("Only active users can book the trek!", "danger")
            return redirect(url_for("view_available_treks"))

        else:
            new_booking = Booking(
                user_id=user_id,
                trek_id=trek_id,
                booking_timestamp=datetime.now(),
                booking_status="booked",
                payment_status="pending"
            )

            trekker_db.session.add(new_booking)
            trek.available_slot -= 1
            trekker_db.session.commit()

            flash("Trek booked successfully!", "success")
            return redirect(url_for('trekker_dashboard'))

@app.route("/view_booked_treks", methods=["GET"])
def view_booked_treks():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))
        if user.role != "trekker":
            flash("Unauthorized access!", "danger")
            return redirect(url_for("login"))

        bookings = Booking.query.filter_by(user_id=user_id).all()
        return render_template(
            "view_booked_treks.html",
            bookings=bookings,
            today=date.today()
        )


@app.route("/trekking_history", methods=["GET"])
def trekking_history():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))
        if user.role != "trekker":
            flash("Unauthorized access!", "danger")
            return redirect(url_for("login"))

        bookings = Booking.query.join(Trek).filter(
            Booking.user_id == user_id,
            Trek.trek_status == "completed"
        ).all()

        return render_template("trekking_history.html", bookings=bookings)


@app.route("/cancel_booking/<int:booking_id>", methods=["GET"])
def cancel_booking(booking_id):
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        if user is None:
            session.clear()
            flash("Session expired. Please login again.", "warning")
            return redirect(url_for("login"))
        if user.role != "trekker":
            flash("Unauthorized access!", "danger")
            return redirect(url_for("login"))

        booking = Booking.query.get(booking_id)

        if booking is None:
            flash("Booking not found!", "danger")
            return redirect(url_for("view_booked_treks"))

        if booking.user_id != user_id:
            flash("You are not authorized to cancel this booking!", "danger")
            return redirect(url_for("view_booked_treks"))

        elif booking.booking_status == "cancelled":
            flash("Booking is already cancelled!", "warning")
            return redirect(url_for("view_booked_treks"))

        elif booking.trek.start_date <= date.today():
            flash("Trek has already started. Cancellation is not allowed!", "danger")
            return redirect(url_for("view_booked_treks"))

        else:
            booking.booking_status = "cancelled"
            booking.payment_status = "refunded"
            booking.trek.available_slot += 1

            trekker_db.session.commit()
            flash("Booking cancelled successfully. Refund initiated.", "success")
            return redirect(url_for("view_booked_treks"))


@app.route("/approve_staff/<int:staff_id>", methods=["GET"])
def approve_staff(staff_id):
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))
    else:
        user_id = session["user_id"]
        user = User.query.get(user_id)
        role = user.role

        if role != "admin":
            flash("Unauthorized access!", "danger")
            return redirect(url_for("login"))

        else:
            staff = User.query.get(staff_id)

            if staff is None:
                flash("Staff member not found!", "danger")
                return redirect(url_for("view_staff"))

            elif staff.role != "trek staff":
                flash("Selected user is not a trek staff member!", "danger")
                return redirect(url_for("view_staff"))

            elif staff.user_status != "pending":
                flash("Staff is already approved!", "warning")
                return redirect(url_for("view_staff"))

            elif staff.user_status == "pending":
                staff.user_status = "active"
                trekker_db.session.commit()
                flash("Staff approved successfully!", "success")
                return redirect(url_for("view_staff"))

if __name__ == "__main__":
    app.run(debug=True)