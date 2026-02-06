import pandas as pd
import sqlite3
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

MODEL_FILE = r"C:\Users\dynes_a8o3v6h\.antigravity\startup project\materials-DB\startup\material_db\material_classifier.joblib"
DB_NAME = r"C:\Users\dynes_a8o3v6h\.antigravity\startup project\materials-DB\startup\material_db\database.db"

def train_model():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("SELECT * FROM materials", conn)
    conn.close()

    if len(df) < 5:
        return "Not enough data to train. Need at least 5 records.", 0

    # Features: force, stress, strain, elasticity
    X = df[['force', 'stress', 'strain', 'elasticity']]
    y = df['category']

    # Handle missing values
    X = X.fillna(0)
    
    # Check if there are at least 2 unique classes
    if len(y.unique()) < 2:
        return "Not enough variety in categories to train.", 0

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    # Save model
    joblib.dump(model, MODEL_FILE)
    
    return f"Model trained with accuracy: {accuracy:.2f}", accuracy

def predict_category(force, stress, strain, elasticity):
    if not os.path.exists(MODEL_FILE):
        return "Model not trained yet."

    model = joblib.load(MODEL_FILE)
    data = pd.DataFrame([[force, stress, strain, elasticity]], 
                        columns=['force', 'stress', 'strain', 'elasticity'])
    prediction = model.predict(data)
    return prediction[0]
