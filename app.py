#The BRAIN
#import login manager
#create login manager instance
#set login view
#initialize w/ app
#slide 14 lec 17
import os
from flask import Flask, render_template, redirect, url_for
from extensions import db, login_manager
#from flask_sqlalchemy import SQLAlchemy
#from flask_login import LoginManager
#from models.models import db, User

# Initialize Flask app
app = Flask(__name__) #creates flask application

instance_path = os.path.join(os.path.dirname(__file__), 'instance')
os.makedirs(instance_path, exist_ok=True)
db_path = os.path.join(instance_path, 'university.db')

app.config['SECRET_KEY'] = 'my-super-secret-key-for-development-only' #used to encrypt session cookies
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///{db_path}' #creates local database file
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(f"Database location: {db_path}")  # Debug remove later
print(f"Database exists: {os.path.exists(db_path)}")

# Initialize extensions
#db = SQLAlchemy(app) #enables database operations
db.init_app(app)
login_manager.init_app(app) #handles user login sessions
login_manager.login_view = 'auth.login'

@login_manager.unauthorized_handler #debug remove later
def unauthorized():
    flash('Log in to access this page.', 'info')
    return redirect(url_for('auth.login'))

# Import models (we'll create these later)
from models.models import User

# Import and register blueprints
from routes import auth, student, teacher, admin

app.register_blueprint(auth.auth_bp) #add login/logout routes
app.register_blueprint(student.student_bp) #add student routes
app.register_blueprint(teacher.teacher_bp)
app.register_blueprint(admin.admin_bp)

@app.route('/')
def index():
    return redirect(url_for('auth.login'))
    
@app.route('/test-db') #debug remove later
def test_db():
    """Debug route to check database contents"""
    users = User.query.all()
    user_list = [f"ID: {u.id}, Username: {u.username}" for u in users]
    return f"<h1>Users in Database:</h1><ul>{''.join([f'<li>{u}</li>' for u in user_list])}</ul>"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        #test user if databse is empty
        if User.query.count() == 0:
            from werkzeug.security import generate_password_hash

            test_user = User(
                username='mluffy',
                password_hash=generate_password_hash('password123'),
                role='student'
            )
            db.session.add(test_user)
            db.session.commit()
            print("Test User Created")
            print(f" Username: {username} ")
            print(f" Password: {password_hash} ")
            print(f" Role: {role} ")

    app.run(debug=True)