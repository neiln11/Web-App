"""
Test Data Creation Script for Teacher Dashboard
Add this code to app.py in the 'if __name__ == "__main__":' section
Replace the existing test user creation code with this
"""

from werkzeug.security import generate_password_hash
from models.models import User, Course, Enrollment

# Check if database is empty
if User.query.count() == 0:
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
