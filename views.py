import os
import pickle
import numpy as np
import pandas as pd
import spacy
from io import BytesIO
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.http import FileResponse
from django.conf import settings
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from .models import PredictionHistory
from .openai_helper import get_doctor_response


# ---------------- LOAD ----------------
nlp = spacy.load("en_core_web_sm")
BASE_DIR = settings.BASE_DIR

model = pickle.load(open(os.path.join(BASE_DIR, 'predictor/ml/model.pkl'), 'rb'))
symptoms_list = pickle.load(open(os.path.join(BASE_DIR, 'predictor/ml/symptoms_list.pkl'), 'rb'))

desc_df = pd.read_csv(os.path.join(BASE_DIR, 'predictor/ml/symptom_Description.csv'))
prec_df = pd.read_csv(os.path.join(BASE_DIR, 'predictor/ml/symptom_precaution.csv'))


# ---------------- SYMPTOM MAP ----------------
symptom_map = {
    "fever": "fever",
    "jwaram": "fever",
    "cough": "cough",
    "daggu": "cough",
    "cold": "cold",
    "jalubu": "cold",
    "headache": "headache",
    "talanoppi": "headache",
    "vomiting": "vomiting",
    "vanti": "vomiting",
    "sneezing": "sneezing",
    "tummu": "sneezing",
    "bp": "high_blood_pressure",
    "diabetes": "diabetes",
}


# ---------------- EXTRACT SYMPTOMS ----------------
def extract_symptoms_from_text(text):
    text = text.lower()
    found = []

    for word, symptom in symptom_map.items():
        if word in text:
            found.append(symptom)

    doc = nlp(text)
    for token in doc:
        word = token.text.replace(" ", "_")
        if word in symptoms_list:
            found.append(word)

    return list(set(found))


# ---------------- SUMMARY FUNCTION ----------------
def generate_summary(disease, precautions):
    first = precautions[0] if precautions else "follow medical advice"
    return f"You may have {disease}. It is advisable to {first} and take proper rest."


# ---------------- PDF ----------------
def create_pdf(symptoms, disease, summary, precautions):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Medical Prediction Report", styles['Title']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Symptoms: {symptoms}", styles['Normal']))
    story.append(Paragraph(f"Disease: {disease}", styles['Normal']))
    story.append(Paragraph(f"Summary: {summary}", styles['Normal']))

    for p in precautions:
        story.append(Paragraph(f"- {p}", styles['Normal']))

    doc.build(story)
    buffer.seek(0)
    return buffer


# ---------------- AUTH ----------------
# Home page now redirects to login_signup
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

# Home page now serves as the symptom entry page
@login_required(login_url='login')
def home(request):
    return render(request, 'home.html')

@login_required(login_url='login')
def predict(request):
    if request.method == 'POST':
        symptoms = request.POST.get('symptoms')
        # Call your ML prediction function
        result = my_prediction_function(symptoms)
        # Save history if needed
        PredictionHistory.objects.create(user=request.user, symptoms=symptoms, disease=result)
        return render(request, 'result.html', {'result': result})
    return redirect('home')

# Updated login view
def login_view(request):
    login_error = None
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            login_error = "Invalid username or password"
    return render(request, 'login_signup.html', {'login_error': login_error})

# Updated signup view
def signup_view(request):
    signup_error = None
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        if not User.objects.filter(username=username).exists():
            User.objects.create_user(username=username, password=password)
            return redirect('login')
        else:
            signup_error = "Username already exists!"
    return render(request, 'login_signup.html', {'signup_error': signup_error})


def logout_view(request):
    logout(request)
    return redirect('home')


# ---------------- DASHBOARD ----------------
@login_required
def dashboard(request):
    history = PredictionHistory.objects.filter(user=request.user).order_by('-date')
    return render(request, "dashboard.html", {'history': history})


# ---------------- PREDICT ----------------
@login_required
def predict(request):
    result = None

    if request.method == "POST":
        user_text = request.POST.get("symptoms", "").lower().strip()
        symptoms = extract_symptoms_from_text(user_text)

        if not symptoms:
            result = "❌ Could not detect symptoms. Please type like: fever, cough, headache."
            return render(request, "result.html", {"result": result})

        input_vector = [0] * len(symptoms_list)

        for s in symptoms:
            if s in symptoms_list:
                index = symptoms_list.index(s)
                input_vector[index] = 1

        pred = model.predict([input_vector])[0]

        # Safe CSV match
        desc_row = desc_df[
            desc_df['Disease'].astype(str).str.lower().str.strip()
            == str(pred).lower().strip()
        ]
        description = desc_row['Description'].values[0] if not desc_row.empty else "Description not available."

        prec_row = prec_df[
            prec_df['Disease'].astype(str).str.lower().str.strip()
            == str(pred).lower().strip()
        ]
        precautions = [p for p in prec_row.values[0][1:] if pd.notna(p)] if not prec_row.empty else ["Consult a doctor."]

        summary = generate_summary(pred, precautions)
        precautions_block = "\n - ".join(precautions)

        PredictionHistory.objects.create(
            user=request.user,
            symptoms=user_text,
            disease=pred
        )

        result = f"""
Predicted Disease : {pred}

AI Summary        : {summary}

Description       : {description}

Precautions       :
 - {precautions_block}


"""

        request.session['pdf_data'] = (user_text, pred, summary, precautions)

    return render(request, "result.html", {"result": result})


# ---------------- PDF DOWNLOAD ----------------
@login_required
def download_pdf(request):
    symptoms, disease, summary, precautions = request.session.get('pdf_data')
    pdf = create_pdf(symptoms, disease, summary, precautions)
    return FileResponse(pdf, as_attachment=True, filename="medical_report.pdf")


# ---------------- CHATBOT ----------------
@login_required
def chatbot(request):
    conversation = request.session.get('chat_history', [])

    if request.method == "POST":
        user_message = request.POST.get("message")
        conversation.append({"role": "user", "content": user_message})

        reply = get_doctor_response(user_message)

        conversation.append({"role": "assistant", "content": reply})
        request.session['chat_history'] = conversation

    return render(request, "chatbot.html", {"conversation": conversation})
