#DATABASE STRUCTURE
from flask_login import UserMixin
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model): #stores all users (students teachers admin) each has id, username, password, role
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.Enum('student', 'teacher', 'admin', name='role_types'), nullable=False)  # 'student', 'teacher', 'admin'
    
    # Relationships/Roles
    enrollments = db.relationship('Enrollment', backref='student', foreign_keys='Enrollment.student_id', lazy='dynamic', cascade='all, delete-orphan')
    taught_courses = db.relationship('Course', backref='teacher', foreign_keys='Course.teacher_id')

    @property
    def enrolled_courses(self):
        return [enrollment.course for enrollment in self.enrollments]
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Course(db.Model): #stores all courses each has id, name, teacher_id, time, capacity
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # e.g., "CS 162"
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    time = db.Column(db.String(50))  # e.g., "TR 3:00-3:50 PM"
    capacity = db.Column(db.Integer, default=10)
    
    # Relationship to enrollments
    enrollments = db.relationship('Enrollment', backref='course', cascade='all, delete-orphan')
    
    @property
    def current_enrollment(self):
        return len(self.enrollments)
    
    @property
    def is_full(self):
        return self.current_enrollment >= self.capacity

class Enrollment(db.Model): #links students to courses
    __tablename__ = 'enrollments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    grade = db.Column(db.Integer, default=0)
    
    # Unique constraint to prevent duplicate enrollments
    __table_args__ = (db.UniqueConstraint('student_id', 'course_id'),)