from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

db = SQLAlchemy()

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(120), nullable=True)
    status = db.Column(db.String(20), default='planned')  # planned, reading, completed
    favorite = db.Column(db.Boolean, default=False)
    rating = db.Column(db.Integer, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='books')

    def mark_completed(self):
        self.status = 'completed'
        self.completed_at = datetime.utcnow()

    def mark_reading(self):
        self.status = 'reading'
        self.started_at = self.started_at or datetime.utcnow()

    def mark_planned(self):
        self.status = 'planned'

    def toggle_favorite(self):
        self.favorite = not self.favorite

    def __repr__(self):
        return f"<Book {self.title} ({self.status})>"


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='User')  # 'User' or 'Admin'

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role.lower() == 'admin'

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"

    books = db.relationship('Book', back_populates='user', cascade='all, delete-orphan')
