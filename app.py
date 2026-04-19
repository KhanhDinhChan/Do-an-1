"""
app.py - Flask Backend Server for TruGuard AI
Integrates with trained scikit-learn model
"""
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pickle
import json
import os
from pathlib import Path

app = Flask(__name__, 
            static_folder='.',
            static_url_path='',
            template_folder='.')
CORS(app)

# ============= MODEL LOADING =============
MODEL_PATH = Path(__file__).parent / 'model'

def load_model():
    """Load trained ML model and vectorizer"""
    try:
        with open(MODEL_PATH / 'model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open(MODEL_PATH / 'vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        print("✓ Model loaded successfully")
        return model, vectorizer
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        return None, None

# Load model on startup
model, vectorizer = load_model()

# ============= ROUTES =============

@app.route('/')
def index():
    """Serve main HTML"""
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    API endpoint for text prediction
    Input: {"text": "..."}
    Output: {"prediction": "Real|Fake", "confidence": 0.95, "scores": {...}}
    """
    if not model or not vectorizer:
        return jsonify({
            "error": "Model not loaded",
            "prediction": "UNKNOWN",
            "confidence": 0.5
        }), 500
    
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # Vectorize text
        X = vectorizer.transform([text])
        
        # Get prediction
        prediction = model.predict(X)[0]
        
        # Get prediction probabilities
        proba = model.predict_proba(X)[0]
        confidence = max(proba) * 100
        
        # Map class to label
        class_names = model.classes_
        prediction_label = str(class_names[0]) if prediction == 0 else str(class_names[1])
        
        # Get index of Real and Fake in class_names
        real_idx = list(class_names).index('Real') if 'Real' in class_names else 0
        fake_idx = list(class_names).index('Fake') if 'Fake' in class_names else 1
        
        return jsonify({
            "text": text[:100] + "..." if len(text) > 100 else text,
            "prediction": prediction_label,
            "confidence": float(round(confidence, 2)),
            "scores": {
                "Real": float(round(proba[real_idx] * 100, 2)),
                "Fake": float(round(proba[fake_idx] * 100, 2)),
            },
            "status": "success"
        })
    
    except Exception as e:
        print(f"Error in prediction: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e), "status": "error"}), 400

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "online",
        "model_loaded": model is not None,
        "vectorizer_loaded": vectorizer is not None
    })

@app.route('/model/<path:filename>')
def serve_model(filename):
    """Serve model files (for frontend access)"""
    file_path = MODEL_PATH / filename
    if file_path.exists():
        with open(file_path, 'rb') as f:
            return f.read()
    return jsonify({"error": "File not found"}), 404

# ============= ERROR HANDLERS =============

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({"error": "Server error"}), 500

# ============= MAIN =============

if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════╗
║         TruGuard AI - Flask Backend Server              ║
╠══════════════════════════════════════════════════════════╣
║                                                           ║
║  Server: http://localhost:5000                          ║
║  Model:  ✓ Scikit-learn (TF-IDF + Naive Bayes)         ║
║  Status: Ready for predictions                          ║
║                                                           ║
║  Endpoints:                                              ║
║  - GET  /            → Main web app                      ║
║  - POST /api/predict → Text prediction                   ║
║  - GET  /api/health  → Health check                      ║
║                                                           ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    app.run(host='localhost', port=5000, debug=True)
