from fastapi import FastAPI, Request, Form, Query
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os, re

app = FastAPI()
templates = Jinja2Templates(directory="templates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Enhanced field synonym list with more natural language variations
field_synonyms = {
    "Patient ID": ["patient id", "id number", "patient number", "id is", "this is patient", "patient's id", "patient identifier"],
    "Diagnosis": ["diagnosis", "diagnosed with", "has", "suffering from", "condition is", "found to have", "shows"],
    "Surgery Type": ["surgery", "surgery type", "underwent", "operation", "procedure", "performed", "surgical intervention"],
    "Kidney Function": ["kidney function", "renal function", "kidney is", "kidney stage", "currently at", "kidney level", "renal status"],
    "Medication": ["medication", "medicine", "prescribed", "given", "treatment", "drugs", "prescription", "taking"],
    "Follow up": ["follow up", "follow-up", "next visit", "checkup", "return after", "come back in", "recommended after"]
}

templates_dict = {
    "urology": list(field_synonyms.keys()),
    "gynecology": [
        "Patient ID", "Pregnancy Week", "Ultrasound Result",
        "Symptoms", "Blood Pressure", "Follow up"
    ]
}

@app.get("/", response_class=HTMLResponse)
async def landing(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    notes_list = []
    if not os.path.exists("notes"):
        os.makedirs("notes")
    for filename in os.listdir("notes"):
        if filename.endswith(".txt"):
            filepath = os.path.join("notes", filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            lines = content.splitlines()
            patient_line = next((line for line in lines if "Patient Name:" in line), "Patient Name: Unknown")
            date_line = next((line for line in lines if "Date & Time:" in line), "Date & Time: Unknown")
            notes_list.append({
                "filename": filename,
                "patient": patient_line.split(":", 1)[-1].strip(),
                "datetime": date_line.split(":", 1)[-1].strip()
            })
    return templates.TemplateResponse("notes_dashboard.html", {"request": request, "notes": notes_list})

@app.get("/view-note", response_class=HTMLResponse)
async def view_note(request: Request, filename: str):
    filepath = os.path.join("notes", filename)
    if not os.path.exists(filepath):
        return HTMLResponse(content="Note not found", status_code=404)

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    fields = {}
    transcript_started = False
    transcript_lines = []

    for line in lines:
        if line.strip().lower().startswith("transcript:"):
            transcript_started = True
            continue
        if transcript_started:
            transcript_lines.append(line)
        elif ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()

    fields["Transcript"] = "\n".join(transcript_lines).strip()
    return templates.TemplateResponse("view_note.html", {"request": request, "fields": fields, "filename": filename})

@app.get("/form", response_class=HTMLResponse)
async def form_note(request: Request):
    return templates.TemplateResponse("form_template.html", {"request": request})

@app.get("/edit-note", response_class=HTMLResponse)
async def edit_note(request: Request, filename: str = Query(...)):
    filepath = os.path.join("notes", filename)
    if not os.path.exists(filepath):
        return HTMLResponse(content="Note not found", status_code=404)

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    fields = {}
    transcript_lines = []
    reading_transcript = False

    for line in lines:
        if line.strip().lower().startswith("transcript:"):
            reading_transcript = True
            continue
        if reading_transcript:
            transcript_lines.append(line)
        elif ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()

    fields["Transcript"] = "\n".join(transcript_lines).strip()
    return templates.TemplateResponse("edit_note.html", {"request": request, "fields": fields, "filename": filename})

@app.post("/update-note/")
async def update_note(request: Request, filename: str = Form(...), transcript: str = Form(...), **kwargs):
    filepath = os.path.join("notes", filename)
    if not os.path.exists(filepath):
        return HTMLResponse(content="Note not found", status_code=404)

    content = ""
    for key in sorted(kwargs.keys()):
        if key not in ["filename", "transcript"]:
            cleaned_val = kwargs[key].strip().replace("\n", " ")
            content += f"{key}: {cleaned_val}\n"

    content += f"\nTranscript:\n{transcript.strip()}\n"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return RedirectResponse(url=f"/view-note?filename={filename}", status_code=303)

def extract_field_value(transcript: str, field: str, synonyms: list) -> str:
    """Improved field value extraction with more flexible pattern matching"""
    for synonym in synonyms:
        # More flexible pattern that handles various natural language constructs
        pattern = re.compile(
            rf"(?:\b{re.escape(synonym)}\b)[\s:,-]*(?:is|was|includes?|with|at|stage|type|currently|as|of)?[\s:,-]*(?:the)?\s*([^\.,;]+?)(?=\b(?:and|or|but|\.|,|;|$))",
            re.IGNORECASE
        )
        match = pattern.search(transcript)
        if match:
            value = match.group(1).strip()
            # Clean up the extracted value
            value = ' '.join(value.split())  # Normalize whitespace
            value = value.rstrip('.,;')    # Remove trailing punctuation
            return value[:200]  # Limit to 200 characters to prevent overly long values
    return "Not Extracted"

@app.post("/save-note/")
async def save_note(department: str = Form(...), patient_name: str = Form(...), transcript: str = Form(...)):
    transcript_lower = transcript.lower()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    filename = f"{patient_name.replace(' ', '_')}_{now.replace(':', '-')}.txt"
    if not os.path.exists("notes"):
        os.makedirs("notes")
    filepath = os.path.join("notes", filename)

    required_fields = templates_dict.get(department, [])
    matched_fields = {}

    for field in required_fields:
        synonyms = field_synonyms.get(field, [field.lower()])
        matched_fields[field] = extract_field_value(transcript_lower, field, synonyms)

    content = f"Patient Name: {patient_name}\nDepartment: {department}\nDate & Time: {now}\n"
    for field in required_fields:
        content += f"{field}: {matched_fields.get(field, 'Not Extracted')}\n"

    content += f"\nTranscript:\n{transcript.strip()}\n"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return {"message": f"Note saved as {filename}"}

@app.post("/analyze-transcript/")
async def analyze_transcript(data: dict):
    department = data.get("department")
    transcript = data.get("transcript", "").lower()

    required_fields = templates_dict.get(department, [])
    present_fields = []
    missing_fields = []

    for field in required_fields:
        synonyms = field_synonyms.get(field, [field.lower()])
        found = any(re.search(rf"\b{re.escape(syn)}\b", transcript, re.IGNORECASE) for syn in synonyms)
        if found:
            present_fields.append(field)
        else:
            missing_fields.append(field)

    return {
        "transcript": transcript,
        "present_fields": present_fields,
        "missing_fields": missing_fields
    }