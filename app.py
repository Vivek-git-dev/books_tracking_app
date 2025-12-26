from flask import Flask, render_template, redirect, url_for, flash, request, abort
from config import Config
from models import db, Book, User
from forms import BookForm, SearchForm, LoginForm, RegisterForm
from datetime import datetime
from flask_login import LoginManager, login_user, login_required, logout_user, current_user


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    # Flask-Login setup
    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return User.query.get(int(user_id))
        except Exception:
            return None

    # Authentication routes
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = RegisterForm()
        if form.validate_on_submit():
            user = User(name=form.name.data.strip(), email=form.email.data.lower().strip(), role=form.role.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Registration successful. Please sign in.', 'success')
            return redirect(url_for('login'))
        return render_template('register.html', form=form)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower().strip()).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash('Logged in successfully.', 'success')
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
            flash('Invalid email or password.', 'danger')
        return render_template('login.html', form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out.', 'success')
        return redirect(url_for('login'))

    @app.route('/')
    @login_required
    def index():
        # show counts and recent books (per-user unless admin)
        q = Book.query.filter_by(user_id=current_user.id)
        total = q.count()
        reading_count = q.filter_by(status='reading').count()
        completed_count = q.filter_by(status='completed').count()
        planned_count = q.filter_by(status='planned').count()
        favorites_count = q.filter_by(favorite=True).count()
        recent = q.order_by(Book.created_at.desc()).limit(6).all()
        return render_template('index.html', total=total, reading_count=reading_count,
                               completed_count=completed_count, planned_count=planned_count,
                               favorites_count=favorites_count, recent=recent)

    @app.route('/books/<section>')
    @login_required
    def books(section):
        # section: reading, completed, planned, favorites
        form = SearchForm(request.args)
        query = form.query.data or ''
        q = Book.query.filter_by(user_id=current_user.id)
        if section == 'reading':
            q = q.filter_by(status='reading')
        elif section == 'completed':
            q = q.filter_by(status='completed')
        elif section == 'planned':
            q = q.filter_by(status='planned')
        elif section == 'favorites':
            q = q.filter_by(favorite=True)
        else:
            # default to all
            section = 'all'
        if query:
            q = q.filter((Book.title.ilike(f"%{query}%")) | (Book.author.ilike(f"%{query}%")))
        books = q.order_by(Book.created_at.desc()).all()
        return render_template('list_books.html', books=books, section=section, form=form)

    @app.route('/books/add', methods=['GET', 'POST'])
    @login_required
    def add_book():
        form = BookForm()
        if form.validate_on_submit():
            book = Book(title=form.title.data.strip(), author=form.author.data.strip() if form.author.data else None,
                        status=form.status.data, favorite=form.favorite.data, rating=form.rating.data or None,
                        notes=form.notes.data)
            # assign owner
            book.user_id = current_user.id
            if book.status == 'reading':
                book.started_at = datetime.utcnow()
            if book.status == 'completed':
                book.completed_at = datetime.utcnow()
            db.session.add(book)
            db.session.commit()
            flash('Book added successfully.', 'success')
            return redirect(url_for('books', section=book.status if not book.favorite else 'favorites'))
        return render_template('book_form.html', form=form, form_title='Add Book')

    @app.route('/books/edit/<int:book_id>', methods=['GET', 'POST'])
    @login_required
    def edit_book(book_id):
        book = Book.query.get_or_404(book_id)
        if book.user_id != current_user.id:
            abort(403)
        form = BookForm(obj=book)
        if form.validate_on_submit():
            book.title = form.title.data.strip()
            book.author = form.author.data.strip() if form.author.data else None
            book.status = form.status.data
            book.favorite = form.favorite.data
            book.rating = form.rating.data or None
            book.notes = form.notes.data
            if book.status == 'reading' and not book.started_at:
                book.started_at = datetime.utcnow()
            if book.status == 'completed' and not book.completed_at:
                book.completed_at = datetime.utcnow()
            db.session.commit()
            flash('Book updated.', 'success')
            return redirect(url_for('books', section=book.status if not book.favorite else 'favorites'))
        return render_template('book_form.html', form=form, form_title='Edit Book', book=book)

    @app.route('/books/delete/<int:book_id>', methods=['POST'])
    @login_required
    def delete_book(book_id):
        book = Book.query.get_or_404(book_id)
        if book.user_id != current_user.id:
            abort(403)
        db.session.delete(book)
        db.session.commit()
        flash('Book deleted.', 'success')
        return redirect(url_for('index'))

    @app.route('/books/toggle_fav/<int:book_id>', methods=['POST'])
    @login_required
    def toggle_fav(book_id):
        book = Book.query.get_or_404(book_id)
        if book.user_id != current_user.id:
            abort(403)
        book.toggle_favorite()
        db.session.commit()
        flash('Favorite updated.', 'success')
        return redirect(request.referrer or url_for('index'))

    @app.route('/books/mark/<int:book_id>/<action>', methods=['POST'])
    @login_required
    def mark_book(book_id, action):
        book = Book.query.get_or_404(book_id)
        if book.user_id != current_user.id:
            abort(403)
        if action == 'reading':
            book.mark_reading()
        elif action == 'completed':
            book.mark_completed()
        elif action == 'planned':
            book.mark_planned()
        db.session.commit()
        flash('Book status updated.', 'success')
        return redirect(request.referrer or url_for('index'))

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
