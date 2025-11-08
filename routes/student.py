from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@login_required
def dashboard():
    # TO DO: Get student's courses and available courses
    return render_template('student/dashboard.html')

@student_bp.route('/enroll', methods=['POST'])
@login_required
def enroll():
    # TO DO: Handle course enrollment
    return jsonify({'status': 'success'})

@student_bp.route('/drop', methods=['POST'])
@login_required
def drop():
    # TO DO: Handle course drop
    return jsonify({'status': 'success'})