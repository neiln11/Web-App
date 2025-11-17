from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, request
from flask_login import login_required, current_user
from models.models import Course, Enrollment, User
from extensions import db

teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher', template_folder='templates/teacher')

@teacher_bp.route('/dashboard')
@login_required
def dashboard():
    """Display all courses taught by the current teacher"""
    # Check if current user is a teacher
    if current_user.role != 'teacher':
        flash('Access Denied. You are not a teacher.', 'danger')
        return redirect(url_for('auth.login'))
    
    # Get all courses this teacher teaches
    # Using the relationship defined in models.py: taught_courses
    taught_courses = current_user.taught_courses
    
    return render_template('teacher/dashboard.html', courses=taught_courses)


@teacher_bp.route('/grades/<int:course_id>')
@login_required
def grades(course_id):
    """Display students and grades for a specific course"""
    # Check if teacher
    if current_user.role != 'teacher':
        flash('Access Denied.', 'danger')
        return redirect(url_for('auth.login'))
    
    # Get the course
    course = Course.query.get_or_404(course_id)
    
    # Verify this teacher teaches this course
    if course.teacher_id != current_user.id:
        flash('You do not teach this course.', 'danger')
        return redirect(url_for('teacher.dashboard'))
    
    # Get all enrollments for this course
    enrollments = course.enrollments
    
    return render_template('teacher/grades.html', course=course, enrollments=enrollments)


@teacher_bp.route('/api/grades/<int:enrollment_id>', methods=['PUT'])
@login_required
def update_grade(enrollment_id):
    """API endpoint to update a student's grade"""
    # Check if teacher
    if current_user.role != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Get the enrollment
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    
    # Verify teacher teaches this course
    if enrollment.course.teacher_id != current_user.id:
        return jsonify({'error': 'You do not teach this course'}), 403
    
    # Get new grade from request
    data = request.get_json()
    new_grade = data.get('grade')
    
    # Validate grade (0-100)
    try:
        new_grade = int(new_grade)
        if new_grade < 0 or new_grade > 100:
            return jsonify({'error': 'Grade must be between 0 and 100'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid grade value'}), 400
    
    # Update grade
    enrollment.grade = new_grade
    db.session.commit()
    
    return jsonify({'success': True, 'grade': new_grade})

