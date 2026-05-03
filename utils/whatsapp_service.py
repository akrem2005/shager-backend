import os
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

class WhatsAppService:
    def __init__(self):
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.from_number = os.getenv('TWILIO_WHATSAPP_NUMBER') # format: 'whatsapp:+14155238886'
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
        else:
            self.client = None

    def send_otp(self, to_phone, otp):
        """
        Sends an OTP code via WhatsApp using Twilio.
        to_phone: target phone number in E.164 format (e.g., '+251911234567')
        """
        if not self.client:
            print(f"DEBUG: WhatsApp OTP to {to_phone}: {otp} (Twilio not configured)")
            return True

        try:
            message = self.client.messages.create(
                from_=self.from_number,
                body=f"Your Shager Salon verification code is: {otp}. Valid for 5 minutes.",
                to=f"whatsapp:{to_phone}"
            )
            return message.sid is not None
        except Exception as e:
            print(f"Error sending WhatsApp: {e}")
            return False

whatsapp_service = WhatsAppService()
