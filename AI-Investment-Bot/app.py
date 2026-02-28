from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
from flask_cors import CORS
import os

from routes.goal_routes import goal_bp
from routes.ai_routes import ai_bp

from services.telegram_service import init_telegram_bot
from services.stock_scorer import get_ranked_stocks, get_nifty100_symbols
from services.cache import get_cache, set_cache

from models import init_app_db


load_dotenv()

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"])

# -------------------- DATABASE CONFIG --------------------
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'MYSQL_URI',
    f"mysql+mysqlconnector://{os.getenv('MYSQL_USER')}:{os.getenv('MYSQL_PASSWORD')}@"
    f"{os.getenv('MYSQL_HOST')}:{os.getenv('MYSQL_PORT')}/{os.getenv('MYSQL_DB')}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')

# -------------------- INITIALIZE DATABASE --------------------
init_app_db(app)

# -------------------- REGISTER ROUTES --------------------
app.register_blueprint(goal_bp, url_prefix='/api/goals')
app.register_blueprint(ai_bp, url_prefix='/api/ai')

# -------------------- CACHE WARMUP (Flask 3 SAFE) --------------------
cache_warmed = False

@app.before_request
def warm_cache_once():
    global cache_warmed
    if cache_warmed:
        return

    try:
        print("🔥 Warming cache...")

        symbols = get_nifty100_symbols()
        stocks = get_ranked_stocks(symbols)

        set_cache("stocks", stocks)

        from services.ai_suggestions import generate_local_ai_suggestions
        ai_data = generate_local_ai_suggestions(stocks)
        set_cache("ai_suggestions", ai_data)

        cache_warmed = True
        print("✅ Cache ready")

    except Exception as e:
        print("⚠️ Cache warmup failed:", e)

# -------------------- API ROUTES --------------------
@app.route("/api/stocks", methods=["GET"])
def api_stocks():
    cached = get_cache("stocks")
    if cached:
        return jsonify(cached)

    try:
        symbols = get_nifty100_symbols()
        ranked = get_ranked_stocks(symbols)
        set_cache("stocks", ranked)
        return jsonify(ranked)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/hello")
def hello():
    return jsonify({"message": "Hello from Flask"})

# -------------------- FRONTEND ROUTES --------------------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/stocks')
def stocks():
    cached = get_cache("stocks")
    if cached:
        return render_template('stocks.html', stocks=cached)

    try:
        symbols = get_nifty100_symbols()
        stocks_data = get_ranked_stocks(symbols)
        set_cache("stocks", stocks_data)
    except Exception as e:
        stocks_data = []
        print("Error loading stocks:", e)

    return render_template('stocks.html', stocks=stocks_data)

# -------------------- MAIN --------------------
if __name__ == '__main__':
    init_telegram_bot(app)
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
