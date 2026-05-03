from flask import Blueprint, jsonify, request
from models import db, Subscription, PaymentRequest, SubscriptionPlan, User, Salon, Specialist
from datetime import datetime, timedelta

subs_bp = Blueprint('subscriptions', __name__)

@subs_bp.route('/plans', methods=['GET'])
def list_available_plans():
    target_type = request.args.get('type', 'client')
    plans = SubscriptionPlan.query.filter_by(target_type=target_type).all()
    return jsonify([{
        "id": p.id,
        "name": p.name,
        "price": p.price,
        "features": p.features
    } for p in plans]), 200

@subs_bp.route('/request', methods=['POST'])
def submit_payment_request():
    data = request.get_json()
    # In a real app, we'd get user_id from JWT token
    user_id = data.get('user_id') 
    plan_id = data.get('plan_id')
    receipt_url = data.get('receipt_url')
    amount = data.get('amount')

    if not all([user_id, plan_id, receipt_url, amount]):
        return jsonify({"error": "Missing required fields"}), 400

    new_request = PaymentRequest(
        user_id=user_id,
        plan_id=plan_id,
        receipt_url=receipt_url,
        amount=amount,
        status='pending'
    )
    db.session.add(new_request)
    db.session.commit()

    return jsonify({"message": "Payment request submitted successfully", "id": new_request.id}), 201

@subs_bp.route('/status/<int:user_id>', methods=['GET'])
def get_subscription_status(user_id):
    # Check for active subscription
    sub = Subscription.query.filter_by(user_id=user_id, status='active').first()
    
    # If no individual sub, check if they own a salon with a sub
    if not sub:
        user = User.query.get(user_id)
        if user and user.role == 'owner':
            salon = Salon.query.filter_by(owner_id=user_id).first()
            if salon:
                sub = Subscription.query.filter_by(salon_id=salon.id, status='active').first()
        elif user and user.role == 'specialist':
            specialist = Specialist.query.filter_by(user_id=user_id).first()
            if specialist:
                sub = Subscription.query.filter_by(specialist_id=specialist.id, status='active').first()

    if not sub:
        return jsonify({"status": "inactive", "message": "No active subscription found"}), 200

    return jsonify({
        "status": "active",
        "plan_id": sub.plan_id,
        "expiry_date": sub.expiry_date.isoformat(),
        "days_left": (sub.expiry_date - datetime.utcnow()).days
    }), 200
