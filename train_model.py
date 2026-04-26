import pandas as pd
import re
import pickle
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

def clean_text(text):
    """Simple text cleaning."""
    text = str(text).lower()
    text = re.sub(r'<.*?>', '', text) # Remove HTML tags
    text = re.sub(r'[^a-zA-Z\s]', '', text) # Remove punctuation/numbers
    return text

def train_model():
    print("Loading dataset...")
    try:
        df = pd.read_csv('dataset.csv')
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return

    print(f"Dataset shape: {df.shape}")
    print("Columns:", df.columns)
    
    # Ensure correct columns
    if 'review' not in df.columns or 'sentiment' not in df.columns:
        print("Error: Dataset must have 'review' and 'sentiment' columns.")
        return

    print("Preprocessing text...")
    # Sampling for speed if dataset is too large (50k is fine, but let's be safe for quick test)
    # Using 10k samples for quick turnaround, uncomment for full training
    # df = df.sample(10000, random_state=42) 
    
    df['cleaned_review'] = df['review'].apply(clean_text)
    
    X = df['cleaned_review']
    y = df['sentiment']

    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training model (TF-IDF + Logistic Regression)...")
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=5000)),
        ('clf', LogisticRegression(n_jobs=-1)) # Use all cores
    ])
    
    pipeline.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = pipeline.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:\n")
    print(classification_report(y_test, y_pred))

    print("Saving model...")
    with open('sentiment_model.pkl', 'wb') as f:
        pickle.dump(pipeline, f)
    print("Model saved to sentiment_model.pkl")

    # Quick Test
    test_reviews = [
        "This movie was absolutely amazing!",
        "I hated every minute of it. Variable waste of time.",
        "It was okay, not great but not terrible."
    ]
    print("\nQuick Test Predictions:")
    for rev in test_reviews:
        pred = pipeline.predict([clean_text(rev)])[0]
        prob = pipeline.predict_proba([clean_text(rev)]).max()
        print(f"'{rev}' -> {pred} ({prob:.2f})")

if __name__ == "__main__":
    train_model()
