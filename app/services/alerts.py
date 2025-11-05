import httpx
from typing import Dict, Any, List
from app.config import settings
import structlog
from telegram import Bot
from telegram.error import TelegramError

logger = structlog.get_logger()


class AlertDispatcher:
    def __init__(self):
        self.telegram_enabled = bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID)
        self.email_enabled = bool(
            (settings.SENDGRID_API_KEY or settings.RESEND_API_KEY) and settings.EMAIL_TO
        )
        self.webhook_enabled = bool(settings.WEBHOOK_URL)
    
    async def send_alert(self, alert_data: Dict[str, Any]) -> List[str]:
        channels_sent = []
        
        if self.telegram_enabled:
            success = await self._send_telegram(alert_data)
            if success:
                channels_sent.append("telegram")
        
        if self.email_enabled:
            success = await self._send_email(alert_data)
            if success:
                channels_sent.append("email")
        
        if self.webhook_enabled:
            success = await self._send_webhook(alert_data)
            if success:
                channels_sent.append("webhook")
        
        return channels_sent
    
    async def _send_telegram(self, alert_data: Dict[str, Any]) -> bool:
        try:
            bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
            
            message = self._format_telegram_message(alert_data)
            
            await bot.send_message(
                chat_id=settings.TELEGRAM_CHAT_ID,
                text=message,
                parse_mode='HTML'
            )
            
            logger.info("Telegram alert sent successfully", alert_id=alert_data.get("id"))
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error: {str(e)}", alert_id=alert_data.get("id"))
            return False
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {str(e)}", alert_id=alert_data.get("id"))
            return False
    
    async def _send_email(self, alert_data: Dict[str, Any]) -> bool:
        if settings.EMAIL_PROVIDER == "sendgrid" and settings.SENDGRID_API_KEY:
            return await self._send_sendgrid_email(alert_data)
        elif settings.EMAIL_PROVIDER == "resend" and settings.RESEND_API_KEY:
            return await self._send_resend_email(alert_data)
        return False
    
    async def _send_sendgrid_email(self, alert_data: Dict[str, Any]) -> bool:
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail
            
            subject = f"🚨 Flight Price Alert: {alert_data.get('origin')} → {alert_data.get('destination')}"
            html_content = self._format_email_html(alert_data)
            
            message = Mail(
                from_email=settings.EMAIL_FROM,
                to_emails=settings.EMAIL_TO,
                subject=subject,
                html_content=html_content
            )
            
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            response = sg.send(message)
            
            logger.info("SendGrid email sent successfully", alert_id=alert_data.get("id"))
            return response.status_code in [200, 201, 202]
            
        except Exception as e:
            logger.error(f"Failed to send SendGrid email: {str(e)}", alert_id=alert_data.get("id"))
            return False
    
    async def _send_resend_email(self, alert_data: Dict[str, Any]) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                subject = f"🚨 Flight Price Alert: {alert_data.get('origin')} → {alert_data.get('destination')}"
                html_content = self._format_email_html(alert_data)
                
                response = await client.post(
                    "https://api.resend.com/emails",
                    headers={
                        "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "from": settings.EMAIL_FROM,
                        "to": [settings.EMAIL_TO],
                        "subject": subject,
                        "html": html_content
                    }
                )
                response.raise_for_status()
                
                logger.info("Resend email sent successfully", alert_id=alert_data.get("id"))
                return True
                
        except Exception as e:
            logger.error(f"Failed to send Resend email: {str(e)}", alert_id=alert_data.get("id"))
            return False
    
    async def _send_webhook(self, alert_data: Dict[str, Any]) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    settings.WEBHOOK_URL,
                    json=alert_data,
                    timeout=10.0
                )
                response.raise_for_status()
                
                logger.info("Webhook alert sent successfully", alert_id=alert_data.get("id"))
                return True
                
        except Exception as e:
            logger.error(f"Failed to send webhook alert: {str(e)}", alert_id=alert_data.get("id"))
            return False
    
    def _format_telegram_message(self, alert_data: Dict[str, Any]) -> str:
        alert_type = alert_data.get("alert_type", "price_drop")
        
        if alert_type == "error_fare":
            emoji = "🔥"
            title = "ERROR FARE DETECTED!"
        else:
            emoji = "📉"
            title = "Price Drop Alert"
        
        message = f"{emoji} <b>{title}</b>\n\n"
        message += f"<b>Route:</b> {alert_data.get('origin')} → {alert_data.get('destination')}\n"
        message += f"<b>Departure:</b> {alert_data.get('departure_date', 'N/A')}\n"
        
        if alert_data.get('return_date'):
            message += f"<b>Return:</b> {alert_data.get('return_date')}\n"
        
        message += f"<b>Airline:</b> {alert_data.get('airline', 'Multiple')}\n"
        message += f"<b>Current Price:</b> {alert_data.get('currency', 'USD')} {alert_data.get('new_price', 0):.2f}\n"
        
        if alert_data.get('old_price'):
            message += f"<b>Previous Price:</b> {alert_data.get('currency', 'USD')} {alert_data.get('old_price', 0):.2f}\n"
            message += f"<b>Drop:</b> {alert_data.get('drop_percentage', 0):.1f}%\n"
        
        if alert_data.get('booking_url'):
            message += f"\n<a href='{alert_data.get('booking_url')}'>Book Now</a>"
        
        return message
    
    def _format_email_html(self, alert_data: Dict[str, Any]) -> str:
        alert_type = alert_data.get("alert_type", "price_drop")
        
        if alert_type == "error_fare":
            color = "#e74c3c"
            title = "🔥 ERROR FARE DETECTED!"
        else:
            color = "#3498db"
            title = "📉 Price Drop Alert"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: {color}; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 20px; border-radius: 0 0 5px 5px; }}
                .price {{ font-size: 32px; font-weight: bold; color: {color}; }}
                .detail {{ margin: 10px 0; }}
                .label {{ font-weight: bold; }}
                .button {{ display: inline-block; background-color: {color}; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{title}</h1>
                </div>
                <div class="content">
                    <div class="detail"><span class="label">Route:</span> {alert_data.get('origin')} → {alert_data.get('destination')}</div>
                    <div class="detail"><span class="label">Departure:</span> {alert_data.get('departure_date', 'N/A')}</div>
                    {f'<div class="detail"><span class="label">Return:</span> {alert_data.get("return_date")}</div>' if alert_data.get('return_date') else ''}
                    <div class="detail"><span class="label">Airline:</span> {alert_data.get('airline', 'Multiple')}</div>
                    <div class="detail">
                        <span class="label">Current Price:</span>
                        <span class="price">{alert_data.get('currency', 'USD')} {alert_data.get('new_price', 0):.2f}</span>
                    </div>
                    {f'<div class="detail"><span class="label">Previous Price:</span> {alert_data.get("currency", "USD")} {alert_data.get("old_price", 0):.2f}</div>' if alert_data.get('old_price') else ''}
                    {f'<div class="detail"><span class="label">Price Drop:</span> {alert_data.get("drop_percentage", 0):.1f}%</div>' if alert_data.get('drop_percentage') else ''}
                    {f'<a href="{alert_data.get("booking_url")}" class="button">Book Now</a>' if alert_data.get('booking_url') else ''}
                </div>
            </div>
        </body>
        </html>
        """
        return html
