import spacy

nlp = spacy.load("en_core_web_sm")

def extract_symptoms(text, symptoms_list):
    doc = nlp(text.lower())
    found = []

    for token in doc:
        word = token.text.replace(" ", "_")
        for s in symptoms_list:
            if word in s:
                found.append(s)

    return list(set(found))
