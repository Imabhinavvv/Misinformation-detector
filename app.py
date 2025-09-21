# app.py
"""
Flask backend API for AI-Powered Misinformation Detection Tool.

Primary endpoint:
  POST /analyze

Expected JSON input (one of):
  { "text": "Some article text..." }
  { "url": "https://example.com/article" }

Expected JSON output:
{
  "credibility_score": 0.85,         # float 0..1
  "prediction_label": "Reliable",    # string label
  "explanation": "Short human text explaining reasoning",
  "confidence": 0.92,                # model confidence (0..1)
  "evidence": ["snippet 1", ...]     # optional supporting snippets
}
"""

from flask import Flask, jsonify
from flask_cors import CORS
from routes.analyze import bp as analyze_bp
from config import Config
from models.db_models import db


def create_app():
    """
    Factory function to create and configure the Flask app.
    """
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    CORS(app)
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(analyze_bp)

    # Root route
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({"message": "Misinformation Detector API is running"}), 200

    # Health check route
    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


# Create the app
app = create_app()

if __name__ == "__main__":
    # Run Flask dev server
    app.run(host="0.0.0.0", port=5000, debug=True)