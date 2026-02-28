from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()

def init_app_db(app):
    db.init_app(app)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100))
    created_at = db.Column(db.Date, default=date.today)

    goals = db.relationship(
        "Goal",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Goal(db.Model):
    __tablename__ = "goals"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    goal_type = db.Column(db.String(50), nullable=False)

    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0.0)
    monthly_required = db.Column(db.Float, nullable=False)

    expected_months = db.Column(db.Integer, nullable=False)
    expected_deadline = db.Column(db.Date, nullable=False)

    created_at = db.Column(db.Date, default=date.today)

    recommendations = db.relationship(
        "GoalRecommendation",
        backref="goal",
        lazy=True,
        cascade="all, delete-orphan"
    )


class GoalRecommendation(db.Model):
    __tablename__ = "goal_recommendations"

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey("goals.id"), nullable=False)

    symbol = db.Column(db.String(20), nullable=False)
    weight_percent = db.Column(db.Integer, nullable=False)
