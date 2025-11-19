"""
API Routes for ACME University Web App
Provides RESTful endpoints for AJAX requests from frontend JavaScript.
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models.models import Course, Enrollment, User
from extensions import db

api_bp = Blueprint('api', __name__, url_prefix='/api')


# ============================================
# GRADE MANAGEMENT ENDPOINTS
# ============================================

@api_bp.route('/grades/<int:course_id>', methods=['GET'])
@login_required
def get_grades(course_id):
    """
    GET /api/grades/<course_id>
    
    Returns all students and their grades for a specific course.
    Only the teacher who teaches the course can access this.
    
    Args:
        course_id: ID of the course
        
    Returns:
        JSON with course info and list of students with grades
        
    Example Response:
        {
            "course_id": 1,
            "course_name": "CS 106",
            "grades": [
                {
                    "enrollment_id": 1,
                    "student_id": 5,
                    "student_name": "mluffy",
                    "grade": 85
                }
            ]
        }
    """
    # Authorization: Only teachers can access grade data
    if current_user.role != 'teacher':
        return jsonify({'error': 'Unauthorized - Teacher access required'}), 403
    
    # Get the course from database
    course = Course.query.get_or_404(course_id)
    
    # Verify current user teaches this course
    if course.teacher_id != current_user.id:
        return jsonify({'error': 'Unauthorized - You do not teach this course'}), 403
    
    # Get all enrollments for this course
    enrollments = Enrollment.query.filter_by(course_id=course_id).all()
    
    # Format data for JSON response
    grades_data = []
    for enrollment in enrollments:
        student = User.query.get(enrollment.student_id)
        grades_data.append({
            'enrollment_id': enrollment.id,
            'student_id': student.id,
            'student_name': student.username,
            'grade': enrollment.grade
        })
    
    return jsonify({
        'course_id': course_id,
        'course_name': course.name,
        'grades': grades_data
    })


@api_bp.route('/grades/<int:course_id>', methods=['PUT'])
@login_required
def update_grade(course_id):
    """
    PUT /api/grades/<course_id>
    
    Updates a student's grade in a specific course.
    Only the teacher who teaches the course can update grades.
    
    Args:
        course_id: ID of the course
        
    Request Body (JSON):
        {
            "enrollment_id": 1,
            "grade": 95
        }
        
    Returns:
        JSON confirmation of update
        
    Example Response:
        {
            "success": true,
            "enrollment_id": 1,
            "new_grade": 95
        }
    """
    # Authorization: Only teachers can update grades
    if current_user.role != 'teacher':
        return jsonify({'error': 'Unauthorized - Teacher access required'}), 403
    
    # Get the course
    course = Course.query.get_or_404(course_id)
    
    # Verify current user teaches this course
    if course.teacher_id != current_user.id:
        return jsonify({'error': 'Unauthorized - You do not teach this course'}), 403
    
    # Get data from request body
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    enrollment_id = data.get('enrollment_id')
    new_grade = data.get('grade')
    
    # Validate input exists
    if enrollment_id is None or new_grade is None:
        return jsonify({'error': 'Missing required fields: enrollment_id and grade'}), 400
    
    # Validate grade is a number between 0-100
    try:
        new_grade = int(new_grade)
        if new_grade < 0 or new_grade > 100:
            return jsonify({'error': 'Grade must be between 0 and 100'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Grade must be a valid number'}), 400
    
    # Get the enrollment record
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    
    # Verify enrollment belongs to this course
    if enrollment.course_id != course_id:
        return jsonify({'error': 'Enrollment does not belong to this course'}), 400
    
    # Update the grade in database
    enrollment.grade = new_grade
    db.session.commit()
    
    return jsonify({
        'success': True,
        'enrollment_id': enrollment_id,
        'new_grade': new_grade,
        'message': 'Grade updated successfully'
    })


# ============================================
# STUDENT INFORMATION ENDPOINTS
# ============================================

@api_bp.route('/students/<int:course_id>', methods=['GET'])
@login_required
def get_students(course_id):
    """
    GET /api/students/<course_id>
    
    Returns all students enrolled in a specific course.
    Teachers can view their courses, admins can view all courses.
    
    Args:
        course_id: ID of the course
        
    Returns:
        JSON with list of enrolled students
        
    Example Response:
        {
            "course_id": 1,
            "course_name": "CS 106",
            "students": [
                {
                    "student_id": 5,
                    "student_name": "mluffy",
                    "enrollment_id": 1
                }
            ]
        }
    """
    # Authorization: Teachers and admins only
    if current_user.role not in ['teacher', 'admin']:
        return jsonify({'error': 'Unauthorized - Teacher or Admin access required'}), 403
    
    # Get the course
    course = Course.query.get_or_404(course_id)
    
    # If teacher, verify they teach this course
    if current_user.role == 'teacher' and course.teacher_id != current_user.id:
        return jsonify({'error': 'Unauthorized - You do not teach this course'}), 403
    
    # Get all enrollments for this course
    enrollments = Enrollment.query.filter_by(course_id=course_id).all()
    
    # Format student data
    students_data = []
    for enrollment in enrollments:
        student = User.query.get(enrollment.student_id)
        students_data.append({
            'student_id': student.id,
            'student_name': student.username,
            'enrollment_id': enrollment.id
        })
    
    return jsonify({
        'course_id': course_id,
        'course_name': course.name,
        'students': students_data,
        'total_students': len(students_data)
    })


# ============================================
# ADMIN ENDPOINTS
# ============================================

@api_bp.route('/admin/users', methods=['GET'])
@login_required
def admin_get_users():
    """
    GET /api/admin/users
    
    Returns all users in the system (admin only).
    
    Returns:
        JSON with list of all users
    """
    # Admin authorization required
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    users = User.query.all()
    users_data = [{
        'id': u.id,
        'username': u.username,
        'role': u.role
    } for u in users]
    
    return jsonify({
        'users': users_data,
        'total': len(users_data)
    })


@api_bp.route('/admin/courses', methods=['GET'])
@login_required
def admin_get_courses():
    """
    GET /api/admin/courses
    
    Returns all courses in the system (admin only).
    
    Returns:
        JSON with list of all courses
    """
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    courses = Course.query.all()
    courses_data = []
    
    for course in courses:
        courses_data.append({
            'id': course.id,
            'name': course.name,
            'teacher_id': course.teacher_id,
            'teacher_name': course.teacher.username if course.teacher else 'N/A',
            'time': course.time,
            'capacity': course.capacity,
            'enrolled': course.current_enrollment,
            'is_full': course.is_full
        })
    
    return jsonify({
        'courses': courses_data,
        'total': len(courses_data)
    })


@api_bp.route('/admin/stats', methods=['GET'])
@login_required
def admin_stats():
    """
    GET /api/admin/stats
    
    Returns system-wide statistics (admin only).
    Useful for dashboard displays.
    
    Returns:
        JSON with various system statistics
    """
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    stats = {
        'total_users': User.query.count(),
        'total_students': User.query.filter_by(role='student').count(),
        'total_teachers': User.query.filter_by(role='teacher').count(),
        'total_admins': User.query.filter_by(role='admin').count(),
        'total_courses': Course.query.count(),
        'total_enrollments': Enrollment.query.count()
    }
    
    # Calculate average class size
    courses = Course.query.all()
    if courses:
        total_enrollment = sum(c.current_enrollment for c in courses)
        stats['average_class_size'] = round(total_enrollment / len(courses), 2)
    else:
        stats['average_class_size'] = 0
    
    return jsonify(stats)


@api_bp.route('/admin/enrollments', methods=['GET'])
@login_required
def admin_get_enrollments():
    """
    GET /api/admin/enrollments
    
    Returns all enrollments in the system (admin only).
    
    Returns:
        JSON with list of all enrollments
    """
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    enrollments = Enrollment.query.all()
    enrollments_data = []
    
    for enrollment in enrollments:
        student = User.query.get(enrollment.student_id)
        course = Course.query.get(enrollment.course_id)
        
        enrollments_data.append({
            'id': enrollment.id,
            'student_id': enrollment.student_id,
            'student_name': student.username if student else 'N/A',
            'course_id': enrollment.course_id,
            'course_name': course.name if course else 'N/A',
            'grade': enrollment.grade
        })
    
    return jsonify({
        'enrollments': enrollments_data,
        'total': len(enrollments_data)
    })


# ============================================
# UTILITY ENDPOINT
# ============================================

@api_bp.route('/health', methods=['GET'])
def health_check():
    """
    GET /api/health
    
    Simple health check endpoint to verify API is running.
    No authentication required.
    
    Returns:
        JSON with status
    """
    return jsonify({
        'status': 'ok',
        'message': 'API is running'
    })