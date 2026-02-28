
"""from flask import Blueprint, request, jsonify, current_app
from models import db, User, Goal
from datetime import datetime, timedelta, date

goal_bp = Blueprint('goal_bp', __name__)

@goal_bp.route('/set', methods=['POST'])
def set_goal():
    data = request.json or {}
    chat_id = data.get('chat_id')
    amount = data.get('amount')
    days = data.get('days', 30)
    if not chat_id or not amount:
        return jsonify({'error':'chat_id and amount required'}), 400
    user = User.query.filter_by(chat_id=chat_id).first()
    if not user:
        user = User(chat_id=chat_id, name=data.get('name','Student'))
        db.session.add(user)
        db.session.commit()
    deadline = date.today() + timedelta(days=int(days))
    goal = Goal(user_id=user.id, target_amount=float(amount), deadline=deadline)
    db.session.add(goal)
    db.session.commit()
    return jsonify({'message':f'Goal set: Save ₹{amount} by {deadline.strftime("%Y-%m-%d")}'})

@goal_bp.route('/progress/<chat_id>', methods=['GET'])
def progress(chat_id):
    user = User.query.filter_by(chat_id=chat_id).first_or_404()
    goals = Goal.query.filter_by(user_id=user.id).all()
    out = []
    for g in goals:
        pct = 0 if g.target_amount == 0 else round((g.saved_amount / g.target_amount) * 100, 2)
        out.append({'id':g.id,'target':g.target_amount,'saved':g.saved_amount,'deadline':g.deadline.isoformat(),'progress_pct':pct})
    return jsonify({'goals':out})
"""

"""from flask import Blueprint, request, jsonify
from models import db, User, Goal, GoalRecommendation
from services.stock_scorer import get_ranked_stocks, get_nifty100_symbols
from math import log, ceil
from datetime import date, timedelta

goal_bp = Blueprint("goal_bp", __name__)

# =========================================================
# POST /api/goals/set
# Create a new investment goal
# =========================================================
@goal_bp.route("/set", methods=["POST"])
def set_goal():
    data = request.get_json() or {}

    # ---------- VALIDATION ----------
    required_fields = ["chat_id", "goal_type", "target_amount", "current_amount"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"{field} is required"}), 400

    chat_id = data["chat_id"]
    goal_type = data["goal_type"]
    target = float(data["target_amount"])
    current = float(data["current_amount"])

    # ---------- USER ----------
    user = User.query.filter_by(chat_id=chat_id).first()
    if not user:
        user = User(chat_id=chat_id, name="Investor")
        db.session.add(user)
        db.session.commit()

    # ---------- CALCULATIONS ----------
    remaining = max(0, target - current)
    monthly_rate = 0.01  # assumed 1% monthly return

    if current > 0:
        months = ceil(log(target / current) / log(1 + monthly_rate))
    else:
        months = max(1, ceil(remaining / 5000))  # fallback

    monthly_required = remaining / months

    # ---------- DEADLINE ----------
    if "deadline" in data and data["deadline"]:
        try:
            deadline = date.fromisoformat(data["deadline"])
        except ValueError:
            return jsonify({"error": "Invalid deadline format (YYYY-MM-DD)"}), 400
    else:
        deadline = date.today() + timedelta(days=months * 30)

    try:
        # ---------- SAVE GOAL ----------
        goal = Goal(
            user_id=user.id,
            goal_type=goal_type,
            target_amount=target,
            current_amount=current,
            monthly_required=monthly_required,
            expected_months=months,
            expected_deadline=deadline
        )
        db.session.add(goal)
        db.session.commit()

        # ---------- STOCK RECOMMENDATIONS ----------
        symbols = get_nifty100_symbols()
        ranked_stocks = get_ranked_stocks(symbols)

        top_stocks = ranked_stocks[:5]

        base_weight = 100 // len(top_stocks)
        remainder = 100 - (base_weight * len(top_stocks))

        for i, stock in enumerate(top_stocks):
            weight = base_weight + (1 if i < remainder else 0)
            db.session.add(
                GoalRecommendation(
                    goal_id=goal.id,
                    symbol=stock["symbol"],
                    weight_percent=weight
                )
            )

        db.session.commit()

        return jsonify({
            "message": "Goal created successfully",
            "monthly_required": round(monthly_required, 2),
            "expected_deadline": deadline.isoformat(),
            "recommended_stocks": top_stocks
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# =========================================================
# GET /api/goals/current/<chat_id>
# Fetch all goals for a user
# =========================================================
@goal_bp.route("/current/<chat_id>", methods=["GET"])
def current_goals(chat_id):
    user = User.query.filter_by(chat_id=chat_id).first_or_404()

    goals = Goal.query.filter_by(user_id=user.id).all()
    response = []

    for goal in goals:
        stocks = GoalRecommendation.query.filter_by(goal_id=goal.id).all()
        response.append({
            "goal_type": goal.goal_type,
            "target_amount": goal.target_amount,
            "current_amount": goal.current_amount,
            "monthly_required": goal.monthly_required,
            "expected_deadline": goal.expected_deadline.isoformat(),
            "stocks": [
                {
                    "symbol": s.symbol,
                    "weight_percent": s.weight_percent
                } for s in stocks
            ]
        })

    return jsonify(response)"""


from flask import Blueprint, request, jsonify
from models import db, User, Goal, GoalRecommendation
from services.stock_scorer import get_ranked_stocks, get_nifty100_symbols
from services.cache import get_cache, set_cache
from math import log, ceil
from datetime import date, timedelta

goal_bp = Blueprint("goal_bp", __name__)


@goal_bp.route("/set", methods=["POST"])
def set_goal():
    data = request.get_json() or {}

    # ---------- VALIDATION ----------
    required_fields = ["chat_id", "goal_type", "target_amount", "current_amount"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"{field} is required"}), 400

    chat_id = data["chat_id"]
    goal_type = data["goal_type"]
    target = float(data["target_amount"])
    current = float(data["current_amount"])


    user = User.query.filter_by(chat_id=chat_id).first()
    if not user:
        user = User(chat_id=chat_id, name="Investor")
        db.session.add(user)
        db.session.commit()

  
    remaining = max(0, target - current)
    monthly_rate = 0.01  # assumed 1% monthly return

    if current > 0:
        months = ceil(log(target / current) / log(1 + monthly_rate))
    else:
        months = max(1, ceil(remaining / 5000))  # fallback

    monthly_required = remaining / months

   
    if data.get("deadline"):
        try:
            deadline = date.fromisoformat(data["deadline"])
        except ValueError:
            return jsonify({"error": "Invalid deadline format (YYYY-MM-DD)"}), 400
    else:
        deadline = date.today() + timedelta(days=months * 30)

    try:
       
        goal = Goal(
            user_id=user.id,
            goal_type=goal_type,
            target_amount=target,
            current_amount=current,
            monthly_required=monthly_required,
            expected_months=months,
            expected_deadline=deadline
        )
        db.session.add(goal)
        db.session.commit()

      
        ranked_stocks = get_cache("stocks")

        if not ranked_stocks:
            symbols = get_nifty100_symbols()
            ranked_stocks = get_ranked_stocks(symbols)
            set_cache("stocks", ranked_stocks)

        top_stocks = ranked_stocks[:5]

        base_weight = 100 // len(top_stocks)
        remainder = 100 - (base_weight * len(top_stocks))

        for i, stock in enumerate(top_stocks):
            weight = base_weight + (1 if i < remainder else 0)
            db.session.add(
                GoalRecommendation(
                    goal_id=goal.id,
                    symbol=stock["symbol"],
                    weight_percent=weight
                )
            )

        db.session.commit()

        return jsonify({
            "message": "Goal created successfully",
            "monthly_required": round(monthly_required, 2),
            "expected_deadline": deadline.isoformat(),
            "recommended_stocks": top_stocks
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500



@goal_bp.route("/current/<chat_id>", methods=["GET"])
def current_goals(chat_id):
    user = User.query.filter_by(chat_id=chat_id).first_or_404()

    goals = Goal.query.filter_by(user_id=user.id).all()
    response = []

    for goal in goals:
        stocks = GoalRecommendation.query.filter_by(goal_id=goal.id).all()
        response.append({
            "goal_type": goal.goal_type,
            "target_amount": goal.target_amount,
            "current_amount": goal.current_amount,
            "monthly_required": goal.monthly_required,
            "expected_deadline": goal.expected_deadline.isoformat(),
            "stocks": [
                {
                    "symbol": s.symbol,
                    "weight_percent": s.weight_percent
                } for s in stocks
            ]
        })

    return jsonify(response)
