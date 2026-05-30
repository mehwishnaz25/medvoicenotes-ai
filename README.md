# MedVoiceNotes AI

A simple FastAPI-based medical notes web app for saving, editing, and viewing voice-transcript notes with template-based field extraction.

## What it includes

- `backend/main.py`: FastAPI application with HTML routes and note storage.
- `backend/templates/`: Jinja2 templates for landing page, forms, dashboard, and note views.
- `requirements.txt`: Python dependencies.
- `.gitignore`: ignores `venv`, IDE files, caches, and local `backend/notes/` data.
- `LICENSE`: MIT open source license.

## Setup

1. Create a virtual environment:

```powershell
python -m venv venv
```

2. Activate it:

```powershell
venv\Scripts\activate
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Run the app from the `backend` folder:

```powershell
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5. Open the app:

- http://127.0.0.1:8000
- Dashboard: http://127.0.0.1:8000/dashboard

## Notes

- Local notes are stored in `backend/notes/`.
- The app expects to be started from the `backend` directory so the `templates/` folder is found.

## Publish to GitHub

1. Create a new repository on GitHub.
2. Add the remote and push:

```powershell
git remote add origin https://github.com/<your-username>/<repo-name>.git
git branch -M main
git push -u origin main
```

If you want, I can also add a license file such as `LICENSE` next.
