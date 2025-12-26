# Books Tracking - Flask App

Simple Flask app to track books you're currently reading, completed, planned, and favorites.

Features:
- Flask + Flask-SQLAlchemy + Flask-WTF
- SQLite database
- Bootstrap 5 UI across all routes

## Quick start

1. Create a virtual environment and install requirements

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the app

```powershell
python app.py
```

3. Open http://127.0.0.1:5000

## Project structure

- `app.py` - main application
- `models.py` - SQLAlchemy models
- `forms.py` - FlaskWTF forms
- `config.py` - config for Flask app
- `templates/` - HTML templates
- `static/` - static CSS and assets

Enjoy!
