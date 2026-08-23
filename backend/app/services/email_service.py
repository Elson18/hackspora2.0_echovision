import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from core.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    @staticmethod
    def send_reset_email(to_email: str, token: str) -> bool:
        subject = "Reset Your Citizen Portal Password"
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        
        html_content = f"""
        <html>
          <body style="font-family: sans-serif; color: #0F172A; line-height: 1.6; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #E2E8F0; border-radius: 12px; background-color: #FFFFFF;">
            <div style="border-bottom: 1px solid #E2E8F0; padding-bottom: 16px; margin-bottom: 24px; text-align: center;">
              <span style="font-size: 20px; font-weight: bold; color: #2563EB;">Citizen Complaint Portal</span>
            </div>
            <p>Hello,</p>
            <p>We received a request to reset your Citizen Complaint Portal password.</p>
            <p>Please click the button below to establish a new password for your account:</p>
            <div style="text-align: center; margin: 32px 0;">
              <a href="{reset_url}" style="background-color: #2563EB; color: #FFFFFF; padding: 12px 24px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">Reset Password</a>
            </div>
            <p>This link expires in {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes.</p>
            <p style="color: #64748B; font-size: 13px; margin-top: 32px; border-top: 1px solid #E2E8F0; padding-top: 16px; font-style: italic;">
              If you did not request this password reset, you can safely ignore this email.
            </p>
          </body>
        </html>
        """
        
        logger.info(f"Logging Password Reset Email: To={to_email}, Expiry={settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES}m")
        
        if not settings.SMTP_HOST:
            logger.info("SMTP_HOST not set, simulated email send completed successfully.")
            return True
            
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = settings.SMTP_FROM_EMAIL
            msg["To"] = to_email
            
            part = MIMEText(html_content, "html")
            msg.attach(part)
            
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                    server.starttls()
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_FROM_EMAIL, to_email, msg.as_string())
            logger.info(f"Email successfully dispatched to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to dispatch reset email: {str(e)}")
            return False
