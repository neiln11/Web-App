from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher')

@teacher_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'teacher':
        flash('Access Denied. You are not a teacher.', 'danger')
        # Instead of redirecting to login, redirect to the user's appropriate dashboard
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.index'))
        else:
            abort(403)  # Forbidden
    
    return "<h1>Teacher Dashboard - Coming Soon!</h1><p>This feature is being developed by Darsh.</p><a href='/logout'>Logout</a>"
#TO DO: Teacher routes will be implemented by teammate

#DELETE above code before commiting/pulling