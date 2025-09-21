from models.model import predict
from services.reputation_service import lookup_reputation
from models.db_models import AnalysisResult, db


def analyze_text(text: str, url: str = None):
    """Analyze text for misinformation and return results with database persistence."""
    # call the ML model
    model_out = predict(text)

    # check reputation and adjust score slightly if we have data
    if url:
        rep = lookup_reputation(url)
        if rep:
            # simple heuristic: blend model score with source reputation
            rep_score = rep.get('score', 0.5)
            model_score = model_out.get('credibility_score', 0.5)
            blended = (0.7 * model_score) + (0.3 * rep_score)
            model_out['credibility_score'] = round(blended, 4)
            model_out['explanation'] += f" Source reputation blended (score={rep_score})."

    # persist result to DB
    try:
        db_obj = AnalysisResult(
            url=url,
            text_excerpt=(text[:200] + '...') if text and len(text) > 200 else text,
            credibility_score=model_out['credibility_score'],
            prediction_label=model_out['prediction_label'],
            confidence=model_out['confidence'],
            explanation=model_out.get('explanation', ''),
            evidence='\n'.join(model_out.get('evidence', [])) if model_out.get('evidence') else None
        )
        db.session.add(db_obj)
        db.session.commit()
        
        model_out['analysis_id'] = db_obj.id
    except Exception as e:
        # Log error but don't fail the request
        print(f"Database error: {e}")
        model_out['analysis_id'] = None

    return model_out
