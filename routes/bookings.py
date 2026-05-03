from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Booking, Service, Specialist, User
from datetime import datetime

bookings_bp = Blueprint('bookings', __name__)

@bookings_bp.route('', methods=['POST'])
@jwt_required()
def create_booking():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Required fields
    salon_id = data.get('salon_id')
    service_id = data.get('service_id')
    booking_time_str = data.get('booking_time') # Expected: 'YYYY-MM-DD HH:MM'
    
    if not salon_id or not service_id or not booking_time_str:
        return jsonify({"error": "Missing required fields"}), 400
    
    try:
        booking_time = datetime.strptime(booking_time_str, '%Y-%m-%d %H:%M')
    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD HH:MM"}), 400

    new_booking = Booking(
        client_id=user_id,
        salon_id=salon_id,
        specialist_id=data.get('specialist_id'),
        service_id=service_id,
        booking_time=booking_time,
        status='pending'
    )
    
    db.session.add(new_booking)
    db.session.commit()
    
    return jsonify({"message": "Booking created", "booking_id": new_booking.id}), 201

@bookings_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_bookings():
    user_id = get_jwt_identity()
    bookings = Booking.query.filter_by(client_id=user_id).order_by(Booking.booking_time.desc()).all()
    
    return jsonify([{
        "id": b.id,
        "salon": b.salon.name,
        "date": b.booking_time.strftime('%b %d, %Y %I:%M %p'),
        "status": b.status,
        "service": Service.query.get(b.service_id).name if b.service_id else "Service"
    } for b in bookings]), 200

@bookings_bp.route('/<int:booking_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_booking(booking_id):
    user_id = get_jwt_identity()
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.client_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403
        
    booking.status = 'cancelled'
    db.session.commit()
    
    return jsonify({"message": "Booking cancelled"}), 200
