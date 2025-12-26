from app import create_app
from models import db, Book

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    b1 = Book(title='The Hobbit', author='J.R.R. Tolkien', status='completed', rating=5, favorite=True)
    b1.completed_at = b1.created_at
    b2 = Book(title='Deep Work', author='Cal Newport', status='reading', rating=4)
    b2.started_at = b2.created_at
    b3 = Book(title='Atomic Habits', author='James Clear', status='planned')
    db.session.add_all([b1, b2, b3])
    db.session.commit()
    print('Seeded database with sample data')
