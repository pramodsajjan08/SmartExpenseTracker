# Smart Expense Tracker

A simple Flask application to record daily expenses and view monthly, daily and category-wise reports.

## Features
- Add and delete expenses
- Daily and monthly totals
- Category-wise spending chart
- Monthly report with daily totals
- SQLite database

## Run on Windows
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Deploy on Render
1. Upload the project files to a GitHub repository.
2. In Render, choose **New + → Web Service** and connect the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Choose an available instance type and deploy.

## Database note
This demo uses SQLite. Render's free web services have an ephemeral filesystem, so SQLite data may be lost when the service restarts or is redeployed. For persistent production data, connect a managed PostgreSQL database and update the application database layer.
