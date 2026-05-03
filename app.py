import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from models import db
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql+mysqlconnector://root:password@localhost/shager_salon')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'shager-secret-key')
    
    # Initialize Extensions
    CORS(app)
    db.init_app(app)
    JWTManager(app)
    Migrate(app, db)
    
    # Register Blueprints
    from routes.auth import auth_bp
    from routes.discovery import discovery_bp
    from routes.bookings import bookings_bp
    from routes.admin import admin_bp
    from routes.subscriptions import subs_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(discovery_bp, url_prefix='/api/discovery')
    app.register_blueprint(bookings_bp, url_prefix='/api/bookings')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(subs_bp, url_prefix='/api/subscriptions')
    
    @app.route('/health')
    def health_check():
        return jsonify({"status": "healthy", "service": "shager-salon-api"})

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
