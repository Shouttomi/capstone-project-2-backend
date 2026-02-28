from flask import Blueprint, jsonify
from services.stock_scorer import get_nifty100_symbols, get_ranked_stocks
from services.ai_suggestions import generate_local_ai_suggestions
from services.cache import get_cache, set_cache

ai_bp = Blueprint("ai_bp", __name__)

@ai_bp.route("/suggestions", methods=["GET"])
def ai_suggestions():
    """
    Cached AI suggestions endpoint
    """

   
    cached = get_cache("ai_suggestions")
    if cached:
        return jsonify(cached)

    try:
       
        symbols = get_nifty100_symbols()
        stocks = get_ranked_stocks(symbols)

       
        suggestions = generate_local_ai_suggestions(stocks)

       
        set_cache("ai_suggestions", suggestions)

        return jsonify(suggestions)

    except Exception as e:
        return jsonify({
            "error": "AI suggestion generation failed",
            "message": str(e)
        }), 500
