from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

trekker_db = SQLAlchemy()

class User(UserMixin, trekker_db.Model):
    def get_id(self):
        return str(self.user_id) 
    user_id = trekker_db.Column(trekker_db.Integer, primary_key = True)
    email = trekker_db.Column(trekker_db.String(255), unique = True, nullable = False)
    password = trekker_db.Column(trekker_db.String(255), nullable = False)
    full_name = trekker_db.Column(trekker_db.String(150), nullable = False)
    role = trekker_db.Column(trekker_db.String(70), nullable = False)
    user_status = trekker_db.Column(trekker_db.String(100), nullable = False)


class Trek(trekker_db.Model):
    trek_id = trekker_db.Column(trekker_db.Integer, primary_key = True)
    name = trekker_db.Column(trekker_db.String(120), nullable = False)
    duration = trekker_db.Column(trekker_db.Integer, nullable = False)
    cost = trekker_db.Column(trekker_db.Integer, nullable = False)
    available_slot = trekker_db.Column(trekker_db.Integer, nullable = False)
    staff_id = trekker_db.Column(trekker_db.Integer, trekker_db.ForeignKey('user.user_id'), nullable=False)
    staff = trekker_db.relationship('User', backref='assigned_treks')
    difficulty_level = trekker_db.Column(trekker_db.String(50), nullable = False)
    location = trekker_db.Column(trekker_db.String(200), nullable = False)
    trek_status = trekker_db.Column(trekker_db.String(100), nullable = False)
    start_date = trekker_db.Column(trekker_db.Date, nullable = False)
    end_date = trekker_db.Column(trekker_db.Date, nullable = False)


class Booking(trekker_db.Model):
    booking_id = trekker_db.Column(trekker_db.Integer, primary_key = True)
    user_id = trekker_db.Column(trekker_db.Integer, trekker_db.ForeignKey('user.user_id'), nullable = False)
    trek_id = trekker_db.Column(trekker_db.Integer, trekker_db.ForeignKey('trek.trek_id'), nullable = False)
    booking_timestamp = trekker_db.Column(trekker_db.DateTime, nullable = False)
    booking_status = trekker_db.Column(trekker_db.String(80), nullable = False)
    payment_status = trekker_db.Column(trekker_db.String(50), nullable=False)
    user = trekker_db.relationship('User', backref='user_bookings')
    trek = trekker_db.relationship('Trek', backref='trek_bookings')