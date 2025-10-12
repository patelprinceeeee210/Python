import os
from datetime import datetime
from io import BytesIO

from flask import Flask, render_template, request, redirect, url_for, send_file, flash
import pandas as pd

# Optional TensorFlow suggestions (graceful fallback)
try:
	import tensorflow as tf  # noqa: F401
	has_tensorflow = True
except Exception:
	has_tensorflow = False


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")
CSV_PATH = os.path.join(DATA_DIR, "resumes.csv")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_IMAGE_EXTS = {"png", "jpg", "jpeg", "gif"}


def load_resumes_dataframe() -> pd.DataFrame:
	if os.path.exists(CSV_PATH):
		return pd.read_csv(CSV_PATH)
	return pd.DataFrame(
		columns=[
			"timestamp",
			"full_name",
			"email",
			"phone",
			"summary",
			"skills",
			"education",
			"experience",
			"projects",
			"photo_path",
		]
	)


def save_resume_to_csv(resume_row: dict) -> None:
	df = load_resumes_dataframe()
	df = pd.concat([df, pd.DataFrame([resume_row])], ignore_index=True)
	df.to_csv(CSV_PATH, index=False)


def suggest_skills(seed_text: str) -> list[str]:
	seed_text_lower = (seed_text or "").lower()
	# Lightweight heuristic suggestions; if TensorFlow is available, we could
	# imagine a more complex model here. This keeps runtime fast without a model file.
	suggestions_pool = {
		"python": ["Flask", "Pandas", "NumPy", "FastAPI"],
		"web": ["HTML", "CSS", "JavaScript", "React"],
		"data": ["Data Cleaning", "Visualization", "Scikit-learn", "SQL"],
		"ml": ["TensorFlow", "Keras", "Model Deployment", "OpenCV"],
		"devops": ["Docker", "CI/CD", "Linux", "Git"],
	}
	collected: list[str] = []
	for key, values in suggestions_pool.items():
		if key in seed_text_lower:
			collected.extend(values)
	# Deduplicate while preserving order
	seen = set()
	unique = []
	for s in collected:
		if s not in seen:
			seen.add(s)
			unique.append(s)
	# Provide a small default if nothing matched
	if not unique:
		unique = ["Communication", "Teamwork", "Problem Solving", "Time Management"]
	return unique[:8]


def _allowed_image(filename: str) -> bool:
	if not filename or "." not in filename:
		return False
	ext = filename.rsplit(".", 1)[1].lower()
	return ext in ALLOWED_IMAGE_EXTS if (ext := ext) else False


@app.route("/")
def index():
	return render_template("index.html", has_tensorflow=has_tensorflow)


@app.route("/preview", methods=["POST"]) 
def preview():
	try:
		full_name = request.form.get("full_name", "").strip()
		email = request.form.get("email", "").strip()
		phone = request.form.get("phone", "").strip()
		summary = request.form.get("summary", "").strip()
		skills = request.form.get("skills", "").strip()
		education = request.form.get("education", "").strip()
		experience = request.form.get("experience", "").strip()
		projects = request.form.get("projects", "").strip()

		if not full_name:
			flash("Please enter your full name.")
			return redirect(url_for("index"))
	except Exception as e:
		flash(f"Error processing form: {str(e)}")
		return redirect(url_for("index"))

	# Handle optional photo upload
	photo_file = request.files.get("photo")
	photo_rel_path = ""
	if photo_file and _allowed_image(photo_file.filename):
		# sanitize filename and make it unique by timestamp
		ext = photo_file.filename.rsplit(".", 1)[1].lower()
		file_id = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
		filename = f"{file_id}.{ext}"
		save_path = os.path.join(UPLOAD_DIR, filename)
		photo_file.save(save_path)
		photo_rel_path = f"uploads/{filename}"

	# Save to CSV
	row = {
		"timestamp": datetime.utcnow().isoformat(),
		"full_name": full_name,
		"email": email,
		"phone": phone,
		"summary": summary,
		"skills": skills,
		"education": education,
		"experience": experience,
		"projects": projects,
		"photo_path": photo_rel_path,
	}
	save_resume_to_csv(row)

	# Suggest skills (uses TF if desired later)
	skill_suggestions = suggest_skills(summary + " " + skills)

	return render_template(
		"preview.html",
		full_name=full_name,
		email=email,
		phone=phone,
		summary=summary,
		skills=skills,
		education=education,
		experience=experience,
		projects=projects,
		skill_suggestions=skill_suggestions,
		has_tensorflow=has_tensorflow,
		photo_rel_path=photo_rel_path,
	)


@app.route("/download", methods=["POST"]) 
def download_pdf():
	try:
		from reportlab.lib.pagesizes import LETTER
		from reportlab.lib.styles import getSampleStyleSheet
		from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, KeepInFrame
		from reportlab.lib import colors

		full_name = request.form.get("full_name", "").strip()
		email = request.form.get("email", "").strip()
		phone = request.form.get("phone", "").strip()
		summary = request.form.get("summary", "").strip()
		skills = request.form.get("skills", "").strip()
		education = request.form.get("education", "").strip()
		experience = request.form.get("experience", "").strip()
		projects = request.form.get("projects", "").strip()
		photo_rel_path = request.form.get("photo_rel_path", "").strip()
	except Exception as e:
		flash(f"Error initializing PDF generation: {str(e)}")
		return redirect(url_for("index"))

	try:
		buffer = BytesIO()
		doc = SimpleDocTemplate(buffer, pagesize=LETTER, leftMargin=36, rightMargin=36, topMargin=40, bottomMargin=36)
		styles = getSampleStyleSheet()

		def heading(text: str):
			return Paragraph(f"<b><font color='#1f2937'>{text}</font></b>", styles["Heading3"]) 

		# Sidebar content
		sidebar_flow = []
		if photo_rel_path:
			photo_abs = os.path.join(STATIC_DIR, photo_rel_path.replace("/", os.sep))
			if os.path.exists(photo_abs):
				sidebar_flow.append(RLImage(photo_abs, width=110, height=110))
				sidebar_flow.append(Spacer(1, 10))
		if full_name:
			sidebar_flow.append(Paragraph(f"<b><font size=14 color='#111827'>{full_name}</font></b>", styles["Title"]))
			sidebar_flow.append(Spacer(1, 6))
		if email or phone:
			sidebar_flow.append(Paragraph(f"<font color='#374151'>{email} | {phone}</font>", styles["Normal"]))
			sidebar_flow.append(Spacer(1, 10))
		if skills:
			sidebar_flow.append(heading("Skills"))
			sidebar_flow.append(Paragraph(skills.replace(",", ", ").replace("\n", ", "), styles["Normal"]))
			sidebar_flow.append(Spacer(1, 10))
		if education:
			sidebar_flow.append(heading("Education"))
			sidebar_flow.append(Paragraph(education.replace("\n", "<br/>"), styles["Normal"]))

		# Main content
		main_flow = []
		if summary:
			main_flow.append(heading("Profile"))
			main_flow.append(Paragraph(summary.replace("\n", "<br/>"), styles["Normal"]))
			main_flow.append(Spacer(1, 8))
		if experience:
			main_flow.append(heading("Work Experience"))
			main_flow.append(Paragraph(experience.replace("\n", "<br/>"), styles["Normal"]))
			main_flow.append(Spacer(1, 8))
		if projects:
			main_flow.append(heading("Projects"))
			main_flow.append(Paragraph(projects.replace("\n", "<br/>"), styles["Normal"]))

		# Fit each column
		sidebar = KeepInFrame(160, 700, sidebar_flow, hAlign='LEFT')
		main = KeepInFrame(350, 700, main_flow, hAlign='LEFT')

		# Two-column table
		table = Table([[sidebar, main]], colWidths=[160, 350])
		table.setStyle(TableStyle([
			('VALIGN', (0,0), (-1,-1), 'TOP'),
			('LEFTPADDING', (0,0), (-1,-1), 8),
			('RIGHTPADDING', (0,0), (-1,-1), 8),
			('TOPPADDING', (0,0), (-1,-1), 2),
			('BOTTOMPADDING', (0,0), (-1,-1), 2),
			('LINEBEFORE', (1,0), (1,0), 0.3, colors.HexColor('#e5e7eb')),
		]))

		story = [table]
		doc.build(story)
		buffer.seek(0)
		filename = f"Resume_{full_name.replace(' ', '_') or 'Download'}.pdf"
		return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")
	except Exception as e:
		flash(f"Error generating PDF: {str(e)}")
		return redirect(url_for("index"))


@app.route("/sample")
def sample_preview():
	sample = {
		"full_name": "Richard Sanchez",
		"email": "richard.sanchez@example.com",
		"phone": "+1 555 010 2030",
		"summary": "Marketing Manager with 7+ years driving growth through data-driven campaigns, brand positioning, and cross-functional leadership. Expert in funnel optimization, GTM strategy, and stakeholder communication.",
		"skills": "Campaign Strategy, SEO, SEM, Google Analytics, HubSpot, A/B Testing, Budgeting, Team Leadership, Content Strategy, CRM",
		"education": "MBA, Marketing — Springfield University (2016)\nBBA — City College (2014)",
		"experience": "Stellar Studio — Marketing Manager (2021–Present): Led 8-person team, increased MQLs by 42%, built attribution dashboards.\nVirgil Group — Senior Associate (2018–2021): Scaled paid media 3x ROAS, launched lifecycle email journeys.\nStudio Broder — Associate (2016–2018): Built brand playbooks and content calendars.",
		"projects": "Repositioned SaaS product to mid-market: +28% ARR YoY.\nLaunched international campaign across 3 regions: +19% MoM signups.",
		"photo_rel_path": "",
	}
	return render_template(
		"preview.html",
		**sample,
		skill_suggestions=["Leadership","Data Analysis","Storytelling","Stakeholder Management"],
		has_tensorflow=has_tensorflow,
	)


@app.route("/sample-pdf")
def sample_pdf():
	# Build PDF from the sample above (no photo by default)
	from reportlab.lib.pagesizes import LETTER
	from reportlab.lib.styles import getSampleStyleSheet
	from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, KeepInFrame
	from reportlab.lib import colors

	sample = {
		"full_name": "Richard Sanchez",
		"email": "richard.sanchez@example.com",
		"phone": "+1 555 010 2030",
		"summary": "Marketing Manager with 7+ years driving growth through data-driven campaigns, brand positioning, and cross-functional leadership. Expert in funnel optimization, GTM strategy, and stakeholder communication.",
		"skills": "Campaign Strategy, SEO, SEM, Google Analytics, HubSpot, A/B Testing, Budgeting, Team Leadership, Content Strategy, CRM",
		"education": "MBA, Marketing — Springfield University (2016)\nBBA — City College (2014)",
		"experience": "Stellar Studio — Marketing Manager (2021–Present): Led 8-person team, increased MQLs by 42%, built attribution dashboards.\nVirgil Group — Senior Associate (2018–2021): Scaled paid media 3x ROAS, launched lifecycle email journeys.\nStudio Broder — Associate (2016–2018): Built brand playbooks and content calendars.",
		"projects": "Repositioned SaaS product to mid-market: +28% ARR YoY.\nLaunched international campaign across 3 regions: +19% MoM signups.",
		"photo_rel_path": "",
	}

	# Reuse the same layout code as in download_pdf
	buffer = BytesIO()
	doc = SimpleDocTemplate(buffer, pagesize=LETTER, leftMargin=36, rightMargin=36, topMargin=40, bottomMargin=36)
	styles = getSampleStyleSheet()

	def heading(text: str):
		return Paragraph(f"<b><font color='#1f2937'>{text}</font></b>", styles["Heading3"]) 

	sidebar_flow = []
	if sample["photo_rel_path"]:
		photo_abs = os.path.join(STATIC_DIR, sample["photo_rel_path"].replace("/", os.sep))
		if os.path.exists(photo_abs):
			sidebar_flow.append(RLImage(photo_abs, width=110, height=110))
			sidebar_flow.append(Spacer(1, 10))
	sidebar_flow.append(Paragraph(f"<b><font size=14 color='#111827'>{sample['full_name']}</font></b>", styles["Title"]))
	sidebar_flow.append(Spacer(1, 6))
	sidebar_flow.append(Paragraph(f"<font color='#374151'>{sample['email']} | {sample['phone']}</font>", styles["Normal"]))
	sidebar_flow.append(Spacer(1, 10))
	sidebar_flow.append(heading("Skills"))
	sidebar_flow.append(Paragraph(sample["skills"].replace(",", ", ").replace("\n", ", "), styles["Normal"]))
	sidebar_flow.append(Spacer(1, 10))
	sidebar_flow.append(heading("Education"))
	sidebar_flow.append(Paragraph(sample["education"].replace("\n", "<br/>"), styles["Normal"]))

	main_flow = []
	main_flow.append(heading("Profile"))
	main_flow.append(Paragraph(sample["summary"].replace("\n", "<br/>"), styles["Normal"]))
	main_flow.append(Spacer(1, 8))
	main_flow.append(heading("Work Experience"))
	main_flow.append(Paragraph(sample["experience"].replace("\n", "<br/>"), styles["Normal"]))
	main_flow.append(Spacer(1, 8))
	main_flow.append(heading("Projects"))
	main_flow.append(Paragraph(sample["projects"].replace("\n", "<br/>"), styles["Normal"]))

	sidebar = KeepInFrame(160, 700, sidebar_flow, hAlign='LEFT')
	main = KeepInFrame(350, 700, main_flow, hAlign='LEFT')
	table = Table([[sidebar, main]], colWidths=[160, 350])
	table.setStyle(TableStyle([
		('VALIGN', (0,0), (-1,-1), 'TOP'),
		('LEFTPADDING', (0,0), (-1,-1), 8),
		('RIGHTPADDING', (0,0), (-1,-1), 8),
		('TOPPADDING', (0,0), (-1,-1), 2),
		('BOTTOMPADDING', (0,0), (-1,-1), 2),
		('LINEBEFORE', (1,0), (1,0), 0.3, colors.HexColor('#e5e7eb')),
	]))

	story = [table]
	doc.build(story)
	buffer.seek(0)
	filename = "Resume_Sample.pdf"
	return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")


if __name__ == "__main__":
	port = int(os.environ.get("PORT", 5000))
	app.run(host="0.0.0.0", port=port, debug=True)
