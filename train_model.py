import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent.parent
data_path = BASE_DIR / "predictor" / "ml" / "dataset.csv"

df = pd.read_csv(data_path)

# Collect all unique symptoms
symptoms = set()

for col in df.columns[1:]:
    df[col] = df[col].astype(str).str.strip()
    symptoms.update(df[col].unique())

symptoms.discard('nan')
symptoms = sorted(symptoms)

# Create binary matrix
X = []

for _, row in df.iterrows():
    row_symptoms = set(row[1:].values)
    row_vector = [1 if symptom in row_symptoms else 0 for symptom in symptoms]
    X.append(row_vector)

X = np.array(X)
y = df.iloc[:, 0]

# Train test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(n_estimators=300)
model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test) * 100
print("Accuracy:", accuracy)

# Save files
pickle.dump(model, open(BASE_DIR / "predictor/ml/model.pkl", "wb"))
pickle.dump(symptoms, open(BASE_DIR / "predictor/ml/symptoms_list.pkl", "wb"))
