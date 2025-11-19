from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models.models import User
from extensions import db, login_manager
 
auth_bp = Blueprint('auth', __name__)

@login_manager.user_loader
#reload user obj from user ID stored in session *called automatically*
#for every request obj is reloaded
#Bridge between session - database 
def load_user(user_id):
    return User.query.get(int(user_id))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('teacher.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin_panel.index'))  # ← ONLY CHANGE THIS LINE
        else:
            return redirect(url_for('auth.login'))

    if request.method == 'POST': #form submission
        username = request.form.get('username')  #get username/password
        password = request.form.get('password')

        print(f"Username: {username}") #debug prints, remove later
        print(f"Password: {password}")

        if not username or not password: #validate there are 2 valid inputs 
            flash('Provide Username and Password', 'error')
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(username=username).first() #query db for user
        
        if user is None or not user.check_password(password): #validate credentials *models.py*
            flash('Invalid username or password', 'error')
            return redirect(url_for('auth.login'))

        login_user(user) #create session
        #next_page = request.args.get('next')
        if user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif user.role == 'teacher':
            return redirect(url_for('teacher.dashboard'))
        elif user.role == 'admin':
            return redirect(url_for('admin.index'))  #changed to admin_panel to avoid conflict with admin blueprint
        else:
            flash('Invalid user role', 'error')
            return redirect(url_for('auth.login'))
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))