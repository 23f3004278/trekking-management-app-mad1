from flask import Flask
from models import trekker_db, User, Trek, Booking # Import your db and models

app = Flask(__name__)

# 1. Configure the database (Example for SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekker.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 2. Initialize the database with the app
trekker_db.init_app(app)

# 3. Create the tables
with app.app_context():
    trekker_db.create_all()
    print("Database created successfully!")

if __name__ == '__main__':
    app.run(debug=True)