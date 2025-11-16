#The BRAIN
#import login manager
#create login manager instance
#set login view
#initialize w/ app
#slide 14 lec 17
import os
from flask import Flask, render_template, redirect, url_for, flash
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
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}' #creates local database file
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
from models.models import User, Course, Enrollment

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
    user_list = [f"ID: {u.id}, Username: {u.username}, Role: {u.role}" for u in users]
    return f"<h1>Users in Database:</h1><ul>{''.join([f'<li>{u}</li>' for u in user_list])}</ul>"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # Check if database is empty
        if User.query.count() == 0:
            from werkzeug.security import generate_password_hash
            
            print("Creating test data...")
            
            # ===== CREATE TEACHER =====
            teacher = User(
                username='ahepworth',
                password_hash=generate_password_hash('password123'),
                role='teacher'
            )
            db.session.add(teacher)
            db.session.commit()
            print(f"✓ Created teacher: {teacher.username}")
            
            # ===== CREATE COURSES =====
            course1 = Course(
                name='CS 162',
                teacher_id=teacher.id,
                time='TR 3:00-3:50 PM',
                capacity=4
            )
            course2 = Course(
                name='CS 106',
                teacher_id=teacher.id,
                time='MWF 2:00-2:50 PM',
                capacity=10
            )
            db.session.add_all([course1, course2])
            db.session.commit()
            print(f"✓ Created courses: {course1.name}, {course2.name}")
            
            # ===== CREATE STUDENTS =====
            student1 = User(
                username='aranganath',
                password_hash=generate_password_hash('password123'),
                role='student'
            )
            student2 = User(
                username='nlittle',
                password_hash=generate_password_hash('password123'),
                role='student'
            )
            student3 = User(
                username='ychen',
                password_hash=generate_password_hash('password123'),
                role='student'
            )
            student4 = User(
                username='jstuart',
                password_hash=generate_password_hash('password123'),
                role='student'
            )
            db.session.add_all([student1, student2, student3, student4])
            db.session.commit()
            print(f"✓ Created 4 students")
            
            # ===== CREATE ENROLLMENTS WITH GRADES =====
            # CS 162 enrollments (4/4 - full class)
            enrollment1 = Enrollment(student_id=student1.id, course_id=course1.id, grade=92)
            enrollment2 = Enrollment(student_id=student2.id, course_id=course1.id, grade=78)
            enrollment3 = Enrollment(student_id=student3.id, course_id=course1.id, grade=95)
            enrollment4 = Enrollment(student_id=student4.id, course_id=course1.id, grade=76)
            
            # CS 106 enrollments (2/10)
            enrollment5 = Enrollment(student_id=student1.id, course_id=course2.id, grade=88)
            enrollment6 = Enrollment(student_id=student3.id, course_id=course2.id, grade=91)
            
            db.session.add_all([
                enrollment1, enrollment2, enrollment3, enrollment4,
                enrollment5, enrollment6
            ])
            db.session.commit()
            print(f"✓ Created enrollments with grades")
            
            print("\n" + "="*50)
            print("TEST DATA CREATED SUCCESSFULLY!")
            print("="*50)
            print("\nTeacher Login:")
            print("  Username: ahepworth")
            print("  Password: password123")
            print("\nStudent Login (for testing):")
            print("  Username: aranganath")
            print("  Password: password123")
            print("\nCourses:")
            print(f"  - CS 162: {course1.current_enrollment}/{course1.capacity} students")
            print(f"  - CS 106: {course2.current_enrollment}/{course2.capacity} students")
            print("="*50 + "\n")

    app.run(debug=True)