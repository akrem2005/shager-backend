import random
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from models import db, User
from utils.whatsapp_service import whatsapp_service

auth_bp = Blueprint('auth', __name__)

# Mock store for OTPs (In production, use Redis)
otp_store = {}

@auth_bp.route('/otp/send', methods=['POST'])
def send_otp():
    data = request.get_json()
    phone = data.get('phone_number')
    
    if not phone:
        return jsonify({"error": "Phone number is required"}), 400
    
    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))
    otp_store[phone] = otp
    
    # Send via WhatsApp
    success = whatsapp_service.send_otp(phone, otp)
    
    if success:
        return jsonify({"message": "OTP sent successfully via WhatsApp"}), 200
    else:
        return jsonify({"error": "Failed to send OTP"}), 500

@auth_bp.route('/otp/verify', methods=['POST'])
def verify_otp():
    data = request.get_json()
    phone = data.get('phone_number')
    otp = data.get('otp')
    
    if not phone or not otp:
        return jsonify({"error": "Phone and OTP are required"}), 400
    
    if otp_store.get(phone) == otp:
        # Check if user exists
        user = User.query.filter_by(phone_number=phone).first()
        is_new_user = False
        
        if not user:
            # Create partial user record
            user = User(phone_number=phone)
            db.session.add(user)
            db.session.commit()
            is_new_user = True
        
        if not user.is_active:
            return jsonify({"error": "This account has been deactivated. Please contact support."}), 403
            
        access_token = create_access_token(identity=user.id)
        
        # Clear OTP
        del otp_store[phone]
        
        return jsonify({
            "access_token": access_token,
            "is_new_user": is_new_user,
            "user": {
                "id": user.id,
                "phone_number": user.phone_number,
                "role": user.role
            }
        }), 200
    else:
        return jsonify({"error": "Invalid OTP"}), 401
