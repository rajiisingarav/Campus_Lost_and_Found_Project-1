# Campus Lost & Found Management System

A beginner-friendly Flask + SQLite web app for reporting lost and found items on a college campus.

## Features
- Student registration and login
- Post lost/found item reports
- Search by title, description, or location
- Filter Lost and Found reports
- Item detail page and claim requests
- View and close your own reports
- SQLite database created automatically

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create a virtual environment (optional):
   `python -m venv venv`
4. Activate it:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Start: `python app.py`
7. Open `http://127.0.0.1:5000`

## Demo account
- Email: `demo@college.edu`
- Password: `demo123`

## Database
`campus_lost_found.db` is created automatically on first run. The app inserts one sample found-item report.

## GitHub
Create a repository and upload the project files. Do not commit real user data or production secrets. Change `app.secret_key` before deployment.
