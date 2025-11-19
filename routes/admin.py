from flask import redirect, url_for
from flask_admin import Admin, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
from wtforms import fields, validators
from sqlalchemy.orm import configure_mappers  # <--- THE ROOT FIX
from models.models import User, Course, Enrollment 
from extensions import db

# === Custom Admin Views ===

class MyAdminIndexView(AdminIndexView):
    """Custom index view to enforce admin login."""
    def is_accessible(self):
        return current_user.is_authenticated and current_user.role == 'admin'

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('auth.login'))

class SecureModelView(ModelView):
    """Base View for all models to enforce authentication."""
    def is_accessible(self):
        return current_user.is_authenticated and current_user.role == 'admin'

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('auth.login'))

# --- User View ---
class UserModelView(SecureModelView):
    column_list = ('id', 'username', 'role')
    
    # Prevent crash by excluding properties Flask-Admin can't handle automatically
    form_excluded_columns = ('password_hash', 'enrollments', 'taught_courses')
    form_columns = ('username', 'role') 

    # Safely add the password field without hacking scaffolding
    form_extra_fields = {
        'password': fields.PasswordField('Password', validators=[
            validators.Optional(), 
            validators.Length(min=6)
        ])
    }

    def on_model_change(self, form, model, is_created):
        # Manually handle password hashing
        if form.password.data:
            model.set_password(form.password.data)
        
        if is_created and not model.password_hash:
            raise validators.ValidationError("Password is required for new users.")

# --- Course View ---
class CourseModelView(SecureModelView):
    # 'teacher' will now work because of configure_mappers() below
    column_list = ('id', 'name', 'teacher', 'time', 'capacity', 'current_enrollment')
    form_columns = ('name', 'teacher', 'time', 'capacity')

# --- Enrollment View ---
class EnrollmentModelView(SecureModelView):
    # 'student' and 'course' will now work because of configure_mappers() below
    column_list = ('id', 'student', 'course', 'grade')
    form_columns = ('student', 'course', 'grade')


# === Initialization ===
def init_admin(app):
    # ROOT FIX: Force SQLAlchemy to build backrefs (teacher, student, course)
    # BEFORE Flask-Admin tries to find them.
    configure_mappers() 
    
    admin = Admin(
        app, 
        name='ACME University Admin', 
        template_mode='bootstrap3', 
        index_view=MyAdminIndexView(url='/admin', endpoint='admin'),
        url='/admin',
        endpoint='admin' 
    )
    
    admin.add_view(UserModelView(User, db.session, name='Users'))
    admin.add_view(CourseModelView(Course, db.session, name='Courses'))
    admin.add_view(EnrollmentModelView(Enrollment, db.session, name='Enrollments'))
    
    return admin