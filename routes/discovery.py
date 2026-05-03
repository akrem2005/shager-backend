from flask import Blueprint, jsonify, request
from models import Salon, Specialist, User

discovery_bp = Blueprint('discovery', __name__)

@discovery_bp.route('/salons', methods=['GET'])
def get_salons():
    category = request.args.get('category')
    query = Salon.query
    
    if category and category != 'All':
        # Assuming categories are stored in a way we can filter (e.g., JSON or string search)
        query = query.filter(Salon.description.contains(category))
        
    salons = query.order_by(Salon.is_premium.desc()).all()
    return jsonify([{
        "id": s.id,
        "name": s.name,
        "address": s.address,
        "rating": s.rating,
        "is_premium": s.is_premium,
        "image_url": "https://picsum.photos/seed/salon/400/300" # Placeholder
    } for s in salons]), 200

@discovery_bp.route('/salons/<int:salon_id>', methods=['GET'])
def get_salon_detail(salon_id):
    salon = Salon.query.get_or_404(salon_id)
    return jsonify({
        "id": salon.id,
        "name": salon.name,
        "address": salon.address,
        "description": salon.description,
        "rating": salon.rating,
        "is_premium": salon.is_premium,
        "services": [{
            "id": svc.id,
            "name": svc.name,
            "price": svc.price,
            "duration": svc.duration
        } for svc in salon.services],
        "specialists": [{
            "id": spec.id,
            "name": spec.user.full_name,
            "profession": spec.profession
        } for spec in salon.specialists]
    }), 200

@discovery_bp.route('/specialists', methods=['GET'])
def get_specialists():
    specialists = Specialist.query.order_by(Specialist.is_vip.desc()).all()
    return jsonify([{
        "id": s.id,
        "name": s.user.full_name,
        "profession": s.profession,
        "rating": 4.8, # Mock rating
        "image_url": "https://picsum.photos/seed/spec/400/300"
    } for s in specialists]), 200
