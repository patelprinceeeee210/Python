# ResumeForge - Flask Resume Builder

A polished, animated resume builder web app using Flask, Jinja, CSS animations, and pandas CSV persistence. Optional TensorFlow presence is detected for a small badge and future enhancements. Export to PDF via ReportLab.

## Features
- Animated, hover-rich UI (subtle 3D tilt, gradients, smooth scroll)
- Resume form with live preview
- Skill suggestions (heuristics; TF-ready)
- CSV persistence with pandas
- Download as PDF

## Requirements
See `requirements.txt`. On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r "requirements.txt"
```

## Run
```powershell
$env:FLASK_APP = "app.py"
python app.py
```
App runs at `http://localhost:5000`.

## Project Structure
- `app.py`: Flask app and routes
- `templates/`: Jinja templates (`layout.html`, `index.html`, `preview.html`)
- `static/css/styles.css`: Styles and animations
- `static/js/main.js`: Interactions (tilt, smooth scroll)
- `data/resumes.csv`: Created on first submit

## Notes
- TensorFlow is optional; if not installed, the app still works.
- PDF export uses ReportLab for consistent output.



