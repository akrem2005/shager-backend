from flask import Blueprint, jsonify, request
from models import db, Salon, Specialist, User, Booking, Subscription, PaymentRequest, SubscriptionPlan
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/stats', methods=['GET'])
def get_dashboard_stats():
    total_salons = Salon.query.count()
    total_specialists = Specialist.query.count()
    total_users = User.query.filter_by(role='client').count()
    
    # Simple revenue calculation from approved payments
    total_revenue = db.session.query(db.func.sum(PaymentRequest.amount)).filter_by(status='approved').scalar() or 0
    
    return jsonify({
        "total_salons": total_salons,
        "total_specialists": total_specialists,
        "total_users": total_users,
        "total_revenue": total_revenue,
        "elite_salons": Salon.query.filter_by(is_premium=True).count(),
        "vip_specialists": Specialist.query.filter_by(is_vip=True).count(),
        "pending_payments": PaymentRequest.query.filter_by(status='pending').count()
    }), 200

@admin_bp.route('/salons', methods=['GET'])
def get_all_salons():
    salons = Salon.query.all()
    return jsonify([{
        "id": s.id,
        "name": s.name,
        "address": s.address,
        "is_premium": s.is_premium,
        "rating": s.rating
    } for s in salons]), 200

@admin_bp.route('/specialists', methods=['GET'])
def get_all_specialists():
    specialists = Specialist.query.all()
    return jsonify([{
        "id": s.id,
        "name": s.user.full_name,
        "profession": s.profession,
        "is_vip": s.is_vip
    } for s in specialists]), 200

@admin_bp.route('/users', methods=['GET'])
def get_all_users():
    users = User.query.filter_by(role='client').all()
    return jsonify([{
        "id": u.id,
        "full_name": u.full_name,
        "phone_number": u.phone_number,
        "created_at": u.created_at.isoformat()
    } for u in users]), 200

@admin_bp.route('/payment-requests', methods=['GET'])
def get_payment_requests():
    requests = PaymentRequest.query.filter_by(status='pending').all()
    return jsonify([{
        "id": r.id,
        "user_id": r.user_id,
        "user_name": User.query.get(r.user_id).full_name,
        "plan_id": r.plan_id,
        "plan_name": SubscriptionPlan.query.get(r.plan_id).name,
        "receipt_url": r.receipt_url,
        "amount": r.amount,
        "created_at": r.created_at.isoformat()
    } for r in requests]), 200

@admin_bp.route('/payment-requests/<int:request_id>/approve', methods=['POST'])
def approve_payment(request_id):
    pay_request = PaymentRequest.query.get_or_404(request_id)
    pay_request.status = 'approved'
    
    # Update or create subscription
    user = User.query.get(pay_request.user_id)
    plan = SubscriptionPlan.query.get(pay_request.plan_id)
    
    # Determine which entity gets the subscription
    salon_id = None
    spec_id = None
    user_id = user.id if user.role == 'client' else None
    
    if user.role == 'owner':
        salon = Salon.query.filter_by(owner_id=user.id).first()
        if salon:
            salon_id = salon.id
            salon.is_premium = True
    elif user.role == 'specialist':
        spec = Specialist.query.filter_by(user_id=user.id).first()
        if spec:
            spec_id = spec.id
            spec.is_vip = True

    new_sub = Subscription(
        user_id=user_id,
        salon_id=salon_id,
        specialist_id=spec_id,
        plan_id=plan.id,
        expiry_date=datetime.utcnow() + timedelta(days=30), # Default 30 days
        status='active'
    )
    db.session.add(new_sub)
    db.session.commit()
    
    return jsonify({"message": "Payment approved and subscription activated"}), 200

@admin_bp.route('/payment-requests/<int:request_id>/reject', methods=['POST'])
def reject_payment(request_id):
    pay_request = PaymentRequest.query.get_or_404(request_id)
    pay_request.status = 'rejected'
    db.session.commit()
    return jsonify({"message": "Payment rejected"}), 200

# --- Subscription Plan Management ---

@admin_bp.route('/plans', methods=['GET'])
def get_plans():
    target_type = request.args.get('type')
    if target_type:
        plans = SubscriptionPlan.query.filter_by(target_type=target_type).all()
    else:
        plans = SubscriptionPlan.query.all()
    
    return jsonify([{
        "id": p.id,
        "name": p.name,
        "price": p.price,
        "features": p.features,
        "target_type": p.target_type
    } for p in plans]), 200

@admin_bp.route('/plans', methods=['POST'])
def create_plan():
    data = request.get_json()
    new_plan = SubscriptionPlan(
        name=data['name'],
        price=data['price'],
        features=data.get('features', []),
        target_type=data['target_type']
    )
    db.session.add(new_plan)
    db.session.commit()
    return jsonify({"message": "Plan created successfully", "id": new_plan.id}), 201

@admin_bp.route('/plans/<int:plan_id>', methods=['PUT'])
def update_plan(plan_id):
    plan = SubscriptionPlan.query.get_or_404(plan_id)
    data = request.get_json()
    
    plan.name = data.get('name', plan.name)
    plan.price = data.get('price', plan.price)
    plan.features = data.get('features', plan.features)
    plan.target_type = data.get('target_type', plan.target_type)
    
    db.session.commit()
    return jsonify({"message": "Plan updated successfully"}), 200

@admin_bp.route('/plans/<int:plan_id>', methods=['DELETE'])
def delete_plan(plan_id):
    plan = SubscriptionPlan.query.get_or_404(plan_id)
    db.session.delete(plan)
    db.session.commit()
    return jsonify({"message": "Plan deleted successfully"}), 200

@admin_bp.route('/salons/feature', methods=['PUT'])
def toggle_salon_feature():
    data = request.get_json()
    salon_id = data.get('salon_id')
    is_featured = data.get('is_featured')
    
    salon = Salon.query.get_or_404(salon_id)
    salon.is_premium = is_featured
    db.session.commit()
    
    return jsonify({"message": f"Salon {salon.name} status updated"}), 200

@admin_bp.route('/specialists/feature', methods=['PUT'])
def toggle_specialist_feature():
    data = request.get_json()
    spec_id = data.get('specialist_id')
    is_vip = data.get('is_vip')
    
    spec = Specialist.query.get_or_404(spec_id)
    spec.is_vip = is_vip
    db.session.commit()
    
    return jsonify({"message": f"Specialist status updated"}), 200

@admin_bp.route('/users/status', methods=['PUT'])
def toggle_user_status():
    data = request.get_json()
    user_id = data.get('user_id')
    is_active = data.get('is_active')
    
    user = User.query.get_or_404(user_id)
    user.is_active = is_active
    db.session.commit()
    
    return jsonify({"message": f"User status updated"}), 200
