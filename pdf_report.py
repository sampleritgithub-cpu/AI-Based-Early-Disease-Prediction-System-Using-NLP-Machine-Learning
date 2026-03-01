from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

def create_pdf(path, symptoms, disease, precautions):
    doc = SimpleDocTemplate(path)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Medical Prediction Report", styles['Title']))
    story.append(Spacer(1, 20))

    story.append(Paragraph(f"Date: {datetime.now()}", styles['Normal']))
    story.append(Spacer(1, 20))

    story.append(Paragraph(f"Symptoms: {symptoms}", styles['Normal']))
    story.append(Paragraph(f"Disease: {disease}", styles['Normal']))
    story.append(Paragraph(f"Precautions: {precautions}", styles['Normal']))

    doc.build(story)
