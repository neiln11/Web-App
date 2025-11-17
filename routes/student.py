#URLS for student actions
from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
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
        return redirect(url_for('auth.login'))
    
    enrolled_courses = current_user.enrolled_courses #get user's enrolled courses using relationship *models.py*

    all_courses = Course.query.all() #Get all courses offered by school

    enrolled_courses_ids = [c.id for c in enrolled_courses] #filter out courses user is already enrolled in
    addable_courses = [course for course in all_courses if course.id not in enrolled_courses_ids] #filter courses that user is not enrolled in
    
    return render_template('student/dashboard.html', enrolled_courses=enrolled_courses, addable_courses=addable_courses) #direct to html page

@student_bp.route('/enroll/<int:course_id>', methods=['POST']) #tells server which course to add
@login_required
def enroll(course_id):
    # TO DO: Handle course enrollment (add course functionality)
    course = Course.query.get_or_404(course_id)
    # Check if current user has correct role
    if current_user.role != 'student':
        flash('Access Denied.', 'danger')
        return redirect(url_for('student.dashboard'))
    # Check if course is full
    if course.is_full:
        flash(f'Cannot enroll in {course.name}. The class is full.', 'warning')
        return redirect(url_for('student.dashboard'))
    # Check if already enrolled
    existing_enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course_id 
    ).first()

    if existing_enrollment:
        flash(f'You are already enrolled in {course.name}.', 'warning')
        return redirect(url_for('student.dashboard'))

    try:
        new_enrollment = Enrollment(student_id=current_user.id, course_id=course_id)
        db.session.add(new_enrollment)
        db.session.commit()
        flash(f'Successfully enrolled in {course.name}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: Could not enroll: {e}', 'danger')
    return redirect(url_for('student.dashboard'))

@student_bp.route('/drop/<int:course_id>', methods=['POST']) #tells server which course to drop
@login_required
def drop(course_id):
    # TO DO: Handle course drop
    course = Course.query.get_or_404(course_id)

    if current_user.role != 'student':
        flash('Access Denied.', 'warning')
        return redirect(url_for('student.dashboard'))

    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course_id
    ).first()

    if not enrollment:
        flash(f'You are not enrolled in {course.name}.', 'warning')
        return redirect(url_for('student.dashboard'))

    # Remove enrollment
    try:
        db.session.delete(enrollment)
        db.session.commit()
        flash(f'Successfully dropped {course.name}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: Could not drop course: {e}', 'danger')

    return redirect(url_for('student.dashboard'))


    # need to clarify routes used for enroll/drop, they all take place on the same tab 'Add Courses'
    # might need to query and delete the Enrollment object instead of
    # relying on the append/remove on the 'enrolled_courses' list.
    # for a simple association table, .remove should work.