def get_doctor_response(message):
    msg = message.lower().strip()

    # ---------- Greetings ----------
    greetings = ["hi", "hello", "hii", "hey", "good morning", "good evening"]
    if any(greet in msg for greet in greetings):
        return (
            "Hello 👋 I am your virtual doctor.\n\n"
            "Please tell me your symptom and what you want to know "
            "(reason / medicine / rest / precautions)."
        )

    # ---------- Knowledge Base ----------
    medical_data = {
        "cough": {
            "reason": "Cough is usually caused by throat infection, cold, flu, allergies, or irritation in the respiratory tract.",
            "medicine": "You can take Cough Syrup like Benadryl or Ascoril, and warm water with honey.",
            "rest": "Take proper rest and avoid cold drinks.",
            "precautions": "Avoid dust, smoke, and cold weather.",
        },
        "fever": {
            "reason": "Fever is a sign that your body is fighting an infection such as viral or bacterial illness.",
            "medicine": "Take Paracetamol (Crocin) and drink plenty of fluids.",
            "rest": "Take bed rest until temperature becomes normal.",
            "precautions": "Do not expose yourself to cold air and stay hydrated.",
        },
        "cold": {
            "reason": "Common cold is caused by viral infection affecting the nose and throat.",
            "medicine": "Take Cetirizine and steam inhalation.",
            "rest": "Proper sleep helps recovery faster.",
            "precautions": "Avoid cold foods and drinks.",
        },
        "headache": {
            "reason": "Headache can occur due to stress, dehydration, lack of sleep, or sinus issues.",
            "medicine": "Take Paracetamol and drink enough water.",
            "rest": "Relax in a calm environment and sleep well.",
            "precautions": "Avoid screen time and loud noise.",
        },
        "sneezing": {
            "reason": "Sneezing happens due to allergies, dust, cold, or nasal infection.",
            "medicine": "Take Cetirizine tablet and do steam inhalation.",
            "rest": "Take rest and avoid exposure to dust.",
            "precautions": "Wear a mask in dusty areas.",
        },
        "aids": {
            "reason": "AIDS is caused by HIV virus which weakens the immune system.",
            "medicine": "Consult a specialist doctor for Antiretroviral Therapy (ART).",
            "rest": "Maintain a healthy lifestyle and proper nutrition.",
            "precautions": "Avoid unsafe contact and never share needles.",
        },
        "diabetes": {
            "reason": "Diabetes occurs when the body cannot properly control blood sugar levels.",
            "medicine": "Take Metformin as prescribed by doctor.",
            "rest": "Follow regular sleep schedule.",
            "precautions": "Avoid sugar foods and do daily exercise.",
        },
        "bp": {
            "reason": "High blood pressure happens when blood force is high in arteries.",
            "medicine": "Take Amlodipine or BP tablets as prescribed.",
            "rest": "Avoid stress and take proper sleep.",
            "precautions": "Reduce salt intake and do walking daily.",
        },
        "vomiting": {
            "reason": "Vomiting can be due to food poisoning, infection, or indigestion.",
            "medicine": "Take ORS and Domperidone tablet.",
            "rest": "Take rest and avoid solid food for some time.",
            "precautions": "Drink clean water and eat light food.",
        },
    }

    # ---------- Question Type Detection ----------
    ask_reason = any(word in msg for word in ["reason", "cause", "why"])
    ask_medicine = any(word in msg for word in ["medicine", "tablet", "syrup", "drug"])
    ask_rest = "rest" in msg
    ask_precaution = any(word in msg for word in ["precaution", "care", "avoid"])

    # ---------- Symptom Check ----------
    for symptom, data in medical_data.items():
        if symptom in msg:

            if ask_reason:
                return data["reason"]

            elif ask_medicine:
                return data["medicine"]

            elif ask_rest:
                return data["rest"]

            elif ask_precaution:
                return data["precautions"]

            else:
                return (
                    f"You mentioned {symptom}. What do you want to know?\n"
                    "👉 Reason / Medicine / Rest / Precautions"
                )

    # ---------- Default reply ----------
    return (
        "I couldn't understand clearly. Please mention your symptom and "
        "what you want to know (reason / medicine / rest / precautions)."
    )
