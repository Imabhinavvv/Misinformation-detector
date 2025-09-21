from flask import Blueprint, request, jsonify, current_app
import validators
import requests
from services.analysis_service import analyze_text
from utils.preprocessing import html_to_text


bp = Blueprint('analyze', __name__)


@bp.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON payload"}), 400


    text = data.get('text')
    url = data.get('url')


    if not text and not url:
        return jsonify({"error": "Provide 'text' or 'url'"}), 400


    if url and not text:
        if not validators.url(url):
            return jsonify({"error": "Invalid URL"}), 400
        try:
            resp = requests.get(url, timeout=7)
            if resp.status_code != 200:
                return jsonify({"error": "Failed to fetch URL content"}), 502
            text = html_to_text(resp.text)
        except Exception as e:
            current_app.logger.exception(e)
            return jsonify({"error": "Error fetching URL"}), 502


    try:
        result = analyze_text(text, url=url)
    except Exception as e:
        current_app.logger.exception(e)
        return jsonify({"error": "Internal error", "detail": str(e)}), 500


    return jsonify(result), 200