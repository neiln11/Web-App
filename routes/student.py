#URLS for student actions
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from models.models import Course, Enrollment, User
from extensions import db


student_bp = Blueprint('student', __name__, url_prefix='/student', template_folder='templates/student')

@student_bp.route('/dashboard') #when user goes to student dashboard
@login_required
def dashboard():
    # TO DO: GET student's courses and available courses
    # Check if current user has correct role
    if current_user.role != 'student':
        flash('Access Denied. You are not a student.', 'danger')
        return redirect(url_for('auth_bp.login'))
    
    enrolled_courses = current_user.enrolled_courses #get user's enrolled courses using relationship *models.py*

    all_courses = Course.query.all() #Get all courses offered by school

    enrolled_courses_ids = [c.id for c in enrolled_courses] #filter out courses user is already enrolled in
    addable_courses = [course for course in all_courses if course.id not in enrolled_course_ids] #filter courses that user is not enrolled in
    
    return render_template('student/dashboard.html', enrolled_courses=enrolled_courses, addable_courses=addable_courses) #direct to html page

@student_bp.route('/enroll/<int:course_id>', methods=['POST']) #tells server which course to add
@login_required
def enroll(course_id):
    # TO DO: Handle course enrollment (add course functionality)
    course = Course.query.get_or_404(course_id)
    # Check if current user has correct role
    if current_user.role != 'student':
        flash('Access Denied.', 'danger')
        return redirect(url_for('student_bp.dashboard'))
    # Check if course is full
    if course.is_full:
        flash(f'Cannot enroll in {course_name}. The class is full.', 'warning')
        return redirect(url_for('student_bp.dashboard'))
    # Check if already enrolled
    if course in current_user.enrolled_courses:
        flash(f'You are already enrolled in {course_name}.', 'warning')
        return redirect(url_for('student_bp.dashboard'))
    # Add course with error fallback
    try:
        current_user.enrolled_courses.append(course)
        db.session.commit()
        flash(f'Enrolled in {course_name}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'ERROR: Could not enroll: {e}', 'danger')

    return redirect(url_for('student_bp.dashboard'))

@student_bp.route('/drop/<int:course_id>', methods=['POST']) #tells server which course to drop
@login_required
def drop(course_id):
    # TO DO: Handle course drop
    course = Course.query.get_or_404(course_id)

    if current_user.role != 'student':
        flash('Access Denied.', 'warning')
        return redirect(for_url('student_bp.dashboard'))

    if course not in current_user.enrolled_courses:
        flash(f'You are not enrolled in {course_name}.', 'warning')
        return redirect(url_for('student_bp.dashboard'))

    try:
        current_user.enrolled_courses.remove(course) #
        db.session.commit()
        flash(f'Dropped {course_name}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: Could not drop: {e}', 'warning')


    # need to clarify routes used for enroll/drop, they all take place on the same tab 'Add Courses'
    # might need to query and delete the Enrollment object instead of
    # relying on the append/remove on the 'enrolled_courses' list.
    # for a simple association table, .remove should work.