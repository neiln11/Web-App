#The BRAIN
#import login manager
#create login manager instance
#set login view
#initialize w/ app
#slide 14 lec 17
# app.py

import os
from flask import Flask, render_template, redirect, url_for, flash
from flask_login import current_user
from extensions import db, login_manager
from models.models import Course, User, Enrollment
from werkzeug.security import generate_password_hash
# Import standard blueprints EXCEPT for the custom 'admin' blueprint
from routes import auth, student, teacher, api 
# Import the Flask-Admin initialization function
from routes.admin import init_admin


# Initialize Flask app
app = Flask(__name__)

instance_path = os.path.join(os.path.dirname(__file__), 'instance')
os.makedirs(instance_path, exist_ok=True)
db_path = os.path.join(instance_path, 'university.db')

app.config['SECRET_KEY'] = 'my-super-secret-key-for-development-only'
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Optional: Set Flask-Admin theme
app.config['FLASK_ADMIN_SWATCH'] = 'flatly' 


print(f"Database location: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

# Initialize extensions
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'auth.login' 

@login_manager.unauthorized_handler
def unauthorized():
    flash('Log in to access this page.', 'info')
    return redirect(url_for('auth.login'))

# Import and register non-admin blueprints
from routes import auth, student, teacher, api

app.register_blueprint(auth.auth_bp)
app.register_blueprint(student.student_bp)
app.register_blueprint(teacher.teacher_bp)
app.register_blueprint(api.api_bp)  # Register API blueprint

# --- Initialize Flask-Admin ---
# This initializes the Flask-Admin interface
init_admin(app) 

@app.route('/')
def index():
    if current_user.is_authenticated:
        # Redirect authenticated users to their dashboard
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('teacher.dashboard'))
        elif current_user.role == 'admin':
            # IMPORTANT: Flask-Admin index is registered with endpoint 'admin.index'
            return redirect(url_for('admin.index'))
    
    # If not authenticated, go to login
    return redirect(url_for('auth.login'))

def setup_test_data(app):
    """Create test users and courses for development"""
    with app.app_context():
        # Check if data already exists
        if User.query.filter_by(username='neil').first():
            print("Test data already exists. Skipping setup.")
            return
            
        print("Creating test users/courses...")

        # --- 1. Create Users ---
        
        # Teachers
        teacher1 = User(username='Ammon Hepworth', role='teacher')
        teacher1.set_password('password')
        
        teacher2 = User(username='Susan Walker', role='teacher')
        teacher2.set_password('password')

        # Students
        student_neil = User(username='neil', role='student')
        student_neil.set_password('password')
        
        student_luffy = User(username='mluffy', role='student')
        student_luffy.set_password('password')
        
        dummy_student = User(username='full_test', role='student')
        dummy_student.set_password('password')
        
        admin_user = User(username='admin', role='admin')
        admin_user.set_password('password')
        
        db.session.add_all([teacher1, teacher2, student_neil, student_luffy, dummy_student, admin_user])

        # --- 2. Create Courses ---
        course1 = Course(name='CS 106', teacher_id=None, time='MWF 2:00-2:50 PM', capacity=20)
        course2 = Course(name='Physics 121', teacher_id=None, time='TR 11:00-11:50 AM', capacity=2)
        course3 = Course(name='Math 101', teacher_id=None, time='MWF 10:00-10:50 AM', capacity=15)
        course4 = Course(name='CS 162', teacher_id=None, time='TR 3:00-3:50 PM', capacity=10)

        db.session.add_all([course1, course2, course3, course4])
        
        # Commit to assign IDs
        db.session.commit()
        
        # --- 3. Assign Teacher IDs ---
        # Assuming Ammon is ID 1 and Susan is ID 2 based on insertion order (but rely on .id for robustness)
        ammon = User.query.filter_by(username='Ammon Hepworth').first()
        susan = User.query.filter_by(username='Susan Walker').first()
        neil = User.query.filter_by(username='neil').first()
        luffy = User.query.filter_by(username='mluffy').first()
        dummy = User.query.filter_by(username='full_test').first()

        course1.teacher_id = ammon.id  # Ammon teaches CS 106
        course2.teacher_id = susan.id  # Susan teaches Physics 121
        course3.teacher_id = ammon.id  # Ammon teaches Math 101
        course4.teacher_id = susan.id  # Susan teaches CS 162
        
        # --- 4. Create Enrollments ---
        
        # Neil's enrollments
        enrollment1 = Enrollment(student_id=neil.id, course_id=course1.id, grade=0)
        enrollment2 = Enrollment(student_id=neil.id, course_id=course4.id, grade=0)
        
        # Luffy's enrollment
        enrollment3 = Enrollment(student_id=luffy.id, course_id=course2.id, grade=0)
        
        # Dummy student to fill Physics 121
        enrollment4 = Enrollment(student_id=dummy.id, course_id=course2.id, grade=0)
        
        db.session.add_all([enrollment1, enrollment2, enrollment3, enrollment4])
        
        # Final commit
        db.session.commit()
        
        print("\n--- Test Data Setup Complete ---")
        print("Students:")
        print("  - neil / password")
        print("  - mluffy / password")
        print("Teachers:")
        print("  - Ammon Hepworth / password")
        print("  - Susan Walker / password")
        print("Admin:")
        print("  - admin / password")
        print("--------------------------------\n")


@app.route('/test-db')
def test_db():
    """Debug route to check database contents"""
    users = User.query.all()
    courses = Course.query.all()
    enrollments = Enrollment.query.all()
    
    output = "<h1>Database Contents</h1>"
    
    output += "<h2>Users:</h2><ul>"
    for u in users:
        output += f"<li>ID: {u.id}, Username: {u.username}, Role: {u.role}</li>"
    output += "</ul>"
    
    output += "<h2>Courses:</h2><ul>"
    for c in courses:
        teacher_name = c.teacher.username if c.teacher else "None"
        output += f"<li>ID: {c.id}, Name: {c.name}, Teacher: {teacher_name}, Enrolled: {c.current_enrollment}/{c.capacity}</li>"
    output += "</ul>"
    
    output += "<h2>Enrollments:</h2><ul>"
    for e in enrollments:
        output += f"<li>Student: {e.student.username}, Course: {e.course.name}, Grade: {e.grade}</li>"
    output += "</ul>"
    
    return output


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        setup_test_data(app)

    app.run(debug=True)