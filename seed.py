from app import create_app
from models import db, SubscriptionPlan, User, Salon, Specialist
import json

app = create_app()

def seed_data():
    with app.app_context():
        # Create tables
        db.create_all()
        
        if SubscriptionPlan.query.count() == 0:
            print("Seeding Subscription Plans...")
            plans = [
                # Salon Plans
                SubscriptionPlan(name="Basic Salon", price=0, target_type="salon", features=json.dumps(["Standard listing", "Basic profile"])),
                SubscriptionPlan(name="Pro Salon", price=1999, target_type="salon", features=json.dumps(["Up to 10 staff", "Enhanced visibility"])),
                SubscriptionPlan(name="Elite Salon", price=4999, target_type="salon", features=json.dumps(["Unlimited staff", "Top-tier discovery"])),
                # Specialist Plans
                SubscriptionPlan(name="Standard Specialist", price=0, target_type="specialist", features=json.dumps(["Basic portfolio", "Standard listing"])),
                SubscriptionPlan(name="VIP Specialist", price=999, target_type="specialist", features=json.dumps(["VIP Badge", "Featured tag"])),
                # Client Plans
                SubscriptionPlan(name="Normal Client", price=0, target_type="client", features=json.dumps(["Standard booking"])),
                SubscriptionPlan(name="Premium Client", price=199, target_type="client", features=json.dumps(["No ads", "Priority booking"]))
            ]
            db.session.add_all(plans)
        
        if User.query.filter_by(phone_number="+251900000000").first() is None:
            print("Creating Admin User...")
            admin = User(phone_number="+251900000000", full_name="Super Admin", role="admin")
            db.session.add(admin)

        if User.query.filter_by(phone_number="+251911111111").first() is None:
            print("Creating Mock Salon Owner...")
            owner = User(phone_number="+251911111111", full_name="Abebe Salon Owner", role="owner")
            db.session.add(owner)
            db.session.commit()
            
            salon = Salon(owner_id=owner.id, name="Luxury Spa", address="Bole, Addis Ababa", description="Premium hair and spa services")
            db.session.add(salon)

        db.session.commit()
        print("Seeding completed successfully!")

if __name__ == "__main__":
    seed_data()
