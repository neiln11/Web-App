from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@login_required
def index():
    if current_user.role != 'admin':
        flash('Access Denied. You are not an admin.', 'danger')
        # Instead of redirecting to login, redirect to the user's appropriate dashboard
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('teacher.dashboard'))
        else:
            abort(403)  # Forbidden
    
    return "<h1>Admin Dashboard - Coming Soon!</h1><p>This feature is being developed by Darsh.</p><a href='/logout'>Logout</a>"

# TO DO: Admin routes to be implemented 
#DELETE above code before commiting/pulling


