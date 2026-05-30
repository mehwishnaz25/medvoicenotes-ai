# MedVoiceNotes AI

A FastAPI web app for saving, editing, and viewing medical notes using voice-to-text dictation with template-based field extraction.

## About the Project

MedVoiceNotes AI helps healthcare professionals quickly document patient information by voice. The app captures voice dictation, converts it to text, and automatically extracts key medical fields into structured note templates. You can then edit, review, and save these notes locally.

## Key Features

- **Voice-to-Text Dictation**: Uses your browser's built-in voice recognition to capture clinical notes hands-free.
- **Template-Based Field Extraction**: Automatically extracts relevant fields (Patient ID, Diagnosis, Medication, etc.) from your dictation.
- **Visual Field Status**: 
  - Green highlights show fields that were successfully extracted
  - Red highlights show missing fields that need to be filled in manually
- **Local Note Storage**: All notes are saved locally on your machine in `backend/notes/` and kept private.
- **Easy Editing & Viewing**: Edit existing notes or view them in a clean dashboard interface.
- **Multiple Departments**: Choose from templates for Urology, Gynecology, and more.

## Setup Instructions

### Step 1: Create a Virtual Environment
```powershell
python -m venv venv
```

### Step 2: Activate the Virtual Environment (Windows)
```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Run the App (from the root folder)
```powershell
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### Step 5: Open the App
- **Landing Page**: http://127.0.0.1:8000
- **Dashboard**: http://127.0.0.1:8000/dashboard

## Project Notes

- **Local Data Storage**: All medical notes are saved in `backend/notes/` and are kept on your machine only.
- **Privacy**: The `.gitignore` file excludes the `backend/notes/` folder from version control, so your local notes will never be accidentally pushed to GitHub or shared publicly.
- **Requirements**: This project uses FastAPI, Uvicorn, Jinja2, and Python 3.7+.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
