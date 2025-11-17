#The BRAIN
#import login manager
#create login manager instance
#set login view
#initialize w/ app
#slide 14 lec 17
# app.py

import os
from flask import Flask, render_template, redirect, url_for, flash
from extensions import db, login_manager
from models.models import Course, User, Enrollment
from werkzeug.security import generate_password_hash

# Initialize Flask app
app = Flask(__name__)

instance_path = os.path.join(os.path.dirname(__file__), 'instance')
os.makedirs(instance_path, exist_ok=True)
db_path = os.path.join(instance_path, 'university.db')

app.config['SECRET_KEY'] = 'my-super-secret-key-for-development-only'
# FIX 1: Use f-string for correct path injection
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(f"Database location: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

# Initialize extensions
db.init_app(app)
login_manager.init_app(app)
# FIX 2: Use blueprint name for login_view
login_manager.login_view = 'auth.login' 

@login_manager.unauthorized_handler
def unauthorized():
    flash('Log in to access this page.', 'info')
    # FIX 2: Use blueprint name in url_for
    return redirect(url_for('auth.login'))

# Import and register blueprints
from routes import auth, student, teacher, admin

app.register_blueprint(auth.auth_bp)
app.register_blueprint(student.student_bp)
app.register_blueprint(teacher.teacher_bp)
app.register_blueprint(admin.admin_bp)

@app.route('/')
def index():
    return redirect(url_for('auth.login'))

def setup_test_data(app):
    with app.app_context():
        if User.query.filter_by(username='neil').first():
            print("Test data already exists. Skipping setup.")
            return
            
        print("Creating test users/courses...")

        # --- 1. Create Users ---
        teacher1 = User(username='Ammon Hepworth', role='teacher')
        teacher1.set_password('password')
        
        teacher2 = User(username='susanwalker', role='teacher')
        teacher2.set_password('password')

        student_neil = User(username='neil', role='student')
        student_neil.set_password('password')
        
        student_luffy = User(username='mluffy', role='student')
        student_luffy.set_password('password')
        
        dummy_student = User(username='full_test', role='student')
        dummy_student.set_password('pass')
        
        db.session.add_all([teacher1, teacher2, student_neil, student_luffy, dummy_student])
        
        # NOTE: Committed later after courses are created.
        # This simplifies the process and avoids repeated commits.

        # --- 2. Create Courses ---
        course1 = Course(name='CS 106', teacher_id=None, time='MWF 2:00-2:50 PM', capacity=20)
        course2 = Course(name='Physics 121', teacher_id=None, time='TR 11:00-11:50 AM', capacity=2)
        course3 = Course(name='Math 101', teacher_id=None, time='MWF 10:00-10:50 AM', capacity=15)
        course4 = Course(name='CS 162', teacher_id=None, time='TR 3:00-3:50 PM', capacity=10)

        db.session.add_all([course1, course2, course3, course4])
        # Commit here to assign IDs to all Users and Courses simultaneously
        db.session.commit()
        
        # --- 3. Assign Teacher IDs (Must be done after Course/User commits) ---
        course1.teacher_id = teacher1.id
        course2.teacher_id = teacher2.id
        course3.teacher_id = teacher1.id
        course4.teacher_id = teacher2.id
        
        # --- 4. Create Enrollments (Explicitly using Enrollment class) ---
        
        # Neil's Courses
        Enrollment(student_id=student_neil.id, course_id=course1.id)
        Enrollment(student_id=student_neil.id, course_id=course4.id)

        # Luffy's Course
        Enrollment(student_id=student_luffy.id, course_id=course2.id)

        # Dummy Enrollment (Makes Physics 121 full)
        Enrollment(student_id=dummy_student.id, course_id=course2.id)

        # Final commit to save teacher associations and all Enrollment records
        db.session.commit()
        
        print("\n--- Test Data Setup Complete ---")
        print("Log in with student: neil / password")
        print("Log in with student: mluffy / password")
        print("Log in with teacher: Ammon Hepworth / password")
        print("--------------------------------\n")


@app.route('/test-db')
def test_db():
    """Debug route to check database contents"""
    users = User.query.all()
    user_list = [f"ID: {u.id}, Username: {u.username}" for u in users]
    return f"<h1>Users in Database:</h1><ul>{''.join([f'<li>{u}</li>' for u in user_list])}</ul>"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        setup_test_data(app)

    app.run(debug=True)