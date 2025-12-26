from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, IntegerField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Optional, NumberRange, Email, EqualTo, ValidationError
import os
from models import User

class BookForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    author = StringField('Author', validators=[Optional()])
    status = SelectField('Status', choices=[('planned', 'Planned'), ('reading', 'Reading'), ('completed', 'Completed')], default='planned')
    favorite = BooleanField('Favorite')
    rating = IntegerField('Rating (0-5)', validators=[Optional(), NumberRange(min=0, max=5)])
    notes = TextAreaField('Notes', validators=[Optional()])
    submit = SubmitField('Save')

class SearchForm(FlaskForm):
    query = StringField('Search', validators=[Optional()])
    submit = SubmitField('Search')


class RegisterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('User', 'User'), ('Admin', 'Admin')], default='User')
    registration_key = PasswordField('Registration Key (for Admin only)', validators=[Optional()])
    submit = SubmitField('Register')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError('Email already registered.')

    def validate_registration_key(self, field):
        # Only required/validated when role is Admin
        if self.role.data == 'Admin':
            expected = os.environ.get('ADMIN_REG_KEY', 'test-admin')
            if not expected:
                raise ValidationError('Server not configured for admin registrations.')
            if not field.data:
                raise ValidationError('Registration key is required for Admin accounts.')
            if field.data.strip() != expected:
                raise ValidationError('Invalid registration key.')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')
