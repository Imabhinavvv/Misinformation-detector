from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class AnalysisResult(db.Model):
    __tablename__ = 'analysis_results'
    
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(512), nullable=True)
    text_excerpt = db.Column(db.Text, nullable=True)
    credibility_score = db.Column(db.Float, nullable=False)
    prediction_label = db.Column(db.String(128), nullable=False)
    confidence = db.Column(db.Float, nullable=True)
    explanation = db.Column(db.Text, nullable=True)
    evidence = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'url': self.url,
            'text_excerpt': self.text_excerpt,
            'credibility_score': self.credibility_score,
            'prediction_label': self.prediction_label,
            'confidence': self.confidence,
            'explanation': self.explanation,
            'evidence': self.evidence,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
