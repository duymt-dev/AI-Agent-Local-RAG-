import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from utils.datetime_helper import get_vietnam_now
from config import Config
from utils.debug_logger import log

class EmailService:
    def __init__(self):
        # Cấu hình SMTP từ config.py
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT
        self.sender_email = Config.EMAIL_SENDER
        self.sender_password = Config.EMAIL_PASSWORD
        self.manager_email = Config.MANAGER_EMAIL
        
        log(f"EmailService initialized - SMTP: {self.smtp_server}:{self.smtp_port}")
        
    def send_appointment_notification(self, appointment_data):
        """
        Gửi email thông báo lịch hẹn mới đến người phụ trách
        """
        try:
            log(f"Sending appointment notification for customer: {appointment_data.get('customer_name')}")
            
            # Tạo email content với HTML template chuyên nghiệp
            subject = f"🔔 Lịch hẹn mới - {appointment_data['customer_name']} - Co-opBank"
            
            html_body = f"""
            <!DOCTYPE html>
            <html lang="vi">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Thông báo lịch hẹn mới - Co-opBank</title>
                <style>
                    * {{
                        margin: 0;
                        padding: 0;
                        box-sizing: border-box;
                    }}
                    
                    body {{
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        line-height: 1.6;
                        color: #333;
                        background-color: #f8f9fa;
                    }}
                    
                    .email-container {{
                        max-width: 600px;
                        margin: 0 auto;
                        background-color: #ffffff;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    }}
                    
                    .header {{
                        background: linear-gradient(135deg, #004a99 0%, #0066cc 50%, #dc2626 100%);
                        color: white;
                        padding: 30px 20px;
                        text-align: center;
                        position: relative;
                    }}
                    
                    .header::before {{
                        content: '';
                        position: absolute;
                        top: 0;
                        left: 0;
                        right: 0;
                        bottom: 0;
                        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="75" cy="75" r="1" fill="rgba(255,255,255,0.1)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
                        opacity: 0.1;
                    }}
                    
                    .bank-logo {{
                        font-size: 28px;
                        font-weight: bold;
                        margin-bottom: 10px;
                        position: relative;
                        z-index: 1;
                    }}
                    
                    .notification-title {{
                        font-size: 20px;
                        font-weight: 600;
                        margin-bottom: 5px;
                        position: relative;
                        z-index: 1;
                    }}
                    
                    .notification-subtitle {{
                        font-size: 14px;
                        opacity: 0.9;
                        position: relative;
                        z-index: 1;
                    }}
                    
                    .content {{
                        padding: 30px 20px;
                    }}
                    
                    .alert-badge {{
                        background: linear-gradient(45deg, #ff6b6b, #ee5a24);
                        color: white;
                        padding: 8px 16px;
                        border-radius: 20px;
                        font-size: 12px;
                        font-weight: bold;
                        display: inline-block;
                        margin-bottom: 20px;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                    }}
                    
                    .customer-info {{
                        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                        border-left: 4px solid #004a99;
                        padding: 20px;
                        border-radius: 8px;
                        margin: 20px 0;
                    }}
                    
                    .info-grid {{
                        display: grid;
                        grid-template-columns: 1fr 1fr;
                        gap: 15px;
                        margin-top: 15px;
                    }}
                    
                    .info-item {{
                        background: white;
                        padding: 15px;
                        border-radius: 6px;
                        border: 1px solid #e9ecef;
                    }}
                    
                    .info-label {{
                        font-size: 12px;
                        color: #6c757d;
                        text-transform: uppercase;
                        font-weight: 600;
                        margin-bottom: 5px;
                        letter-spacing: 0.5px;
                    }}
                    
                    .info-value {{
                        font-size: 14px;
                        color: #333;
                        font-weight: 500;
                    }}
                    
                    .highlight {{
                        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
                        border: 1px solid #ffc107;
                        padding: 15px;
                        border-radius: 6px;
                        margin: 20px 0;
                    }}
                    
                    .highlight-title {{
                        color: #856404;
                        font-weight: 600;
                        margin-bottom: 8px;
                        font-size: 14px;
                    }}
                    
                    .highlight-text {{
                        color: #856404;
                        font-size: 13px;
                    }}
                    
                    .action-buttons {{
                        text-align: center;
                        margin: 25px 0;
                    }}
                    
                    .btn {{
                        display: inline-block;
                        padding: 12px 24px;
                        background: linear-gradient(135deg, #004a99 0%, #dc2626 100%);
                        color: white;
                        text-decoration: none;
                        border-radius: 6px;
                        font-weight: 600;
                        font-size: 14px;
                        margin: 0 10px;
                        transition: all 0.3s ease;
                    }}
                    
                    .btn:hover {{
                        transform: translateY(-2px);
                        box-shadow: 0 4px 12px rgba(0, 74, 153, 0.3);
                    }}
                    
                    .footer {{
                        background: #f8f9fa;
                        padding: 20px;
                        text-align: center;
                        border-top: 1px solid #e9ecef;
                    }}
                    
                    .footer-text {{
                        color: #6c757d;
                        font-size: 12px;
                        margin-bottom: 10px;
                    }}
                    
                    .footer-links {{
                        margin-top: 15px;
                    }}
                    
                    .footer-links a {{
                        color: #004a99;
                        text-decoration: none;
                        margin: 0 10px;
                        font-size: 12px;
                    }}
                    
                    .timestamp {{
                        background: #e9ecef;
                        padding: 10px;
                        border-radius: 4px;
                        text-align: center;
                        margin-top: 15px;
                    }}
                    
                    .timestamp-text {{
                        color: #6c757d;
                        font-size: 11px;
                        font-weight: 500;
                    }}
                    
                    @media (max-width: 600px) {{
                        .info-grid {{
                            grid-template-columns: 1fr;
                        }}
                        
                        .content {{
                            padding: 20px 15px;
                        }}
                        
                        .header {{
                            padding: 20px 15px;
                        }}
                    }}
                </style>
            </head>
            <body>
                <div class="email-container">
                    <!-- Header -->
                    <div class="header">
                        <div class="bank-logo">🏦 Co-opBank</div>
                        <div class="notification-title">🔔 Thông báo lịch hẹn mới</div>
                        <div class="notification-subtitle">Hệ thống quản lý lịch hẹn khách hàng</div>
                    </div>
                    
                    <!-- Content -->
                    <div class="content">
                        
                        <p style="font-size: 16px; margin-bottom: 20px; color: #333;">
                            <strong>Kính gửi Quản lý,</strong><br>
                            Hệ thống vừa nhận được yêu cầu đặt lịch hẹn mới từ khách hàng. Vui lòng xem xét và xử lý.
                        </p>
                        
                        <!-- Customer Information -->
                        <div class="customer-info">
                            <h3 style="color: #004a99; margin-bottom: 15px; font-size: 16px;">
                                👤 Thông tin khách hàng
                            </h3>
                            <div class="info-grid">
                                <div class="info-item">
                                    <div class="info-label">Tên khách hàng</div>
                                    <div class="info-value">{appointment_data['customer_name']}</div>
                                </div>
                                <div class="info-item">
                                    <div class="info-label">Số điện thoại</div>
                                    <div class="info-value">{appointment_data.get('customer_phone', 'N/A')}</div>
                                </div>
                                <div class="info-item">
                                    <div class="info-label">Ngày hẹn</div>
                                    <div class="info-value">{appointment_data['appointment_date']}</div>
                                </div>
                            </div>
                        </div>
                        
                        <!-- Additional Information -->
                        <div class="highlight">
                            <div class="highlight-title">📝 Thông tin bổ sung</div>
                            <div class="highlight-text">{appointment_data.get('other_info', 'Không có thông tin bổ sung')}</div>
                        </div>
                        <!-- Timestamp -->
                        <div class="timestamp">
                            <div class="timestamp-text">
                                ⏰ Thời gian tạo: {get_vietnam_now().strftime('%d/%m/%Y %H:%M:%S')}
                            </div>
                        </div>
                    </div>
                    
                    <!-- Footer -->
                    <div class="footer">
                        <div class="footer-text">
                            <strong>Ngân hàng Hợp tác xã Việt Nam (Co-opBank)</strong><br>
                            Hệ thống quản lý lịch hẹn tự động
                        </div>
                        <div class="footer-links">
                            <a href="https://www.co-opbank.vn/">Trang chủ</a> 
                            <a href="https://www.co-opbank.vn/CreditFund/Supports">Hỗ trợ</a> 
                            <a href="https://www.co-opbank.vn/Contact/HeadQuarter">Liên hệ</a>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Tạo message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.manager_email
            msg['Subject'] = subject
            
            # Sử dụng HTML thay vì plain text
            msg.attach(MIMEText(html_body, 'html', 'utf-8'))
            
            # Gửi email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            
            text = msg.as_string()
            server.sendmail(self.sender_email, self.manager_email, text)
            server.quit()
            
            log(f"Email notification sent successfully to {self.manager_email}")
            return True
            
        except Exception as e:
            log(f"Failed to send email notification: {str(e)}", 'ERROR')
            return False
    
    def send_appointment_confirmation(self, appointment_data, recipient_email):
        """
        Gửi email xác nhận lịch hẹn cho khách hàng
        """
        try:
            log(f"Sending appointment confirmation to customer: {recipient_email}")
            
            subject = f"✅ Xác nhận lịch hẹn thành công - Co-opBank"
            
            html_body = f"""
            <!DOCTYPE html>
            <html lang="vi">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Xác nhận lịch hẹn - Co-opBank</title>
                <style>
                    * {{
                        margin: 0;
                        padding: 0;
                        box-sizing: border-box;
                    }}
                    
                    body {{
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        line-height: 1.6;
                        color: #333;
                        background-color: #f8f9fa;
                    }}
                    
                    .email-container {{
                        max-width: 600px;
                        margin: 0 auto;
                        background-color: #ffffff;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    }}
                    
                    .header {{
                        background: linear-gradient(135deg, #004a99 0%, #0066cc 50%, #dc2626 100%);
                        color: white;
                        padding: 30px 20px;
                        text-align: center;
                        position: relative;
                    }}
                    
                    .header::before {{
                        content: '';
                        position: absolute;
                        top: 0;
                        left: 0;
                        right: 0;
                        bottom: 0;
                        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="75" cy="75" r="1" fill="rgba(255,255,255,0.1)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
                        opacity: 0.1;
                    }}
                    
                    .bank-logo {{
                        font-size: 28px;
                        font-weight: bold;
                        margin-bottom: 10px;
                        position: relative;
                        z-index: 1;
                    }}
                    
                    .success-title {{
                        font-size: 24px;
                        font-weight: 600;
                        margin-bottom: 5px;
                        position: relative;
                        z-index: 1;
                    }}
                    
                    .success-subtitle {{
                        font-size: 14px;
                        opacity: 0.9;
                        position: relative;
                        z-index: 1;
                    }}
                    
                    .content {{
                        padding: 30px 20px;
                    }}
                    
                    .success-badge {{
                        background: linear-gradient(45deg, #28a745, #20c997);
                        color: white;
                        padding: 8px 16px;
                        border-radius: 20px;
                        font-size: 12px;
                        font-weight: bold;
                        display: inline-block;
                        margin-bottom: 20px;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                    }}
                    
                    .greeting {{
                        font-size: 18px;
                        color: #333;
                        margin-bottom: 20px;
                        text-align: center;
                    }}
                    
                    .appointment-details {{
                        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                        border-left: 4px solid #004a99;
                        padding: 25px;
                        border-radius: 8px;
                        margin: 20px 0;
                    }}
                    
                    .appointment-title {{
                        color: #004a99;
                        margin-bottom: 20px;
                        font-size: 18px;
                        font-weight: 600;
                        text-align: center;
                    }}
                    
                    .info-grid {{
                        display: grid;
                        grid-template-columns: 1fr 1fr;
                        gap: 15px;
                        margin-top: 15px;
                    }}
                    
                    .info-item {{
                        background: white;
                        padding: 15px;
                        border-radius: 6px;
                        border: 1px solid #e9ecef;
                        text-align: center;
                    }}
                    
                    .info-label {{
                        font-size: 12px;
                        color: #6c757d;
                        text-transform: uppercase;
                        font-weight: 600;
                        margin-bottom: 5px;
                        letter-spacing: 0.5px;
                    }}
                    
                    .info-value {{
                        font-size: 14px;
                        color: #333;
                        font-weight: 500;
                    }}
                    
                    .highlight {{
                        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
                        border: 1px solid #28a745;
                        padding: 20px;
                        border-radius: 6px;
                        margin: 20px 0;
                    }}
                    
                    .highlight-title {{
                        color: #155724;
                        font-weight: 600;
                        margin-bottom: 10px;
                        font-size: 16px;
                        text-align: center;
                    }}
                    
                    .highlight-text {{
                        color: #155724;
                        font-size: 14px;
                        text-align: center;
                    }}
                    
                    .instructions {{
                        background: #fff3cd;
                        border: 1px solid #ffc107;
                        padding: 20px;
                        border-radius: 6px;
                        margin: 20px 0;
                    }}
                    
                    .instructions-title {{
                        color: #856404;
                        font-weight: 600;
                        margin-bottom: 10px;
                        font-size: 16px;
                    }}
                    
                    .instructions-list {{
                        color: #856404;
                        font-size: 14px;
                        padding-left: 20px;
                    }}
                    
                    .instructions-list li {{
                        margin-bottom: 8px;
                    }}
                    
                    .contact-info {{
                        background: #e7f3ff;
                        border: 1px solid #b3d9ff;
                        padding: 20px;
                        border-radius: 6px;
                        margin: 20px 0;
                        text-align: center;
                    }}
                    
                    .contact-title {{
                        color: #004085;
                        font-weight: 600;
                        margin-bottom: 10px;
                        font-size: 16px;
                    }}
                    
                    .contact-details {{
                        color: #004085;
                        font-size: 14px;
                    }}
                    
                    .footer {{
                        background: #f8f9fa;
                        padding: 20px;
                        text-align: center;
                        border-top: 1px solid #e9ecef;
                    }}
                    
                    .footer-text {{
                        color: #6c757d;
                        font-size: 12px;
                        margin-bottom: 10px;
                    }}
                    
                    .footer-links {{
                        margin-top: 15px;
                    }}
                    
                    .footer-links a {{
                        color: #004a99;
                        text-decoration: none;
                        margin: 0 10px;
                        font-size: 12px;
                    }}
                    
                    .thank-you {{
                        text-align: center;
                        margin: 30px 0;
                        font-size: 16px;
                        color: #333;
                        font-weight: 500;
                    }}
                    
                    @media (max-width: 600px) {{
                        .info-grid {{
                            grid-template-columns: 1fr;
                        }}
                        
                        .content {{
                            padding: 20px 15px;
                        }}
                        
                        .header {{
                            padding: 20px 15px;
                        }}
                    }}
                </style>
            </head>
            <body>
                <div class="email-container">
                    <!-- Header -->
                    <div class="header">
                        <div class="bank-logo">🏦 Co-opBank</div>
                        <div class="success-title">✅ Xác nhận lịch hẹn thành công</div>
                        <div class="success-subtitle">Ngân hàng Hợp tác xã Việt Nam</div>
                    </div>
                    
                    <!-- Content -->
                    <div class="content">
                        <div class="success-badge">🎉 Đặt lịch thành công</div>
                        
                        <div class="greeting">
                            <strong>Kính gửi {appointment_data['customer_name']},</strong><br>
                            Chúng tôi xin chân thành cảm ơn bạn đã tin tưởng và lựa chọn dịch vụ của Co-opBank.
                        </div>
                        
                        <!-- Appointment Details -->
                        <div class="appointment-details">
                            <div class="appointment-title">📅 Thông tin lịch hẹn của bạn</div>
                            <div class="info-grid">
                                <div class="info-item">
                                    <div class="info-label">Tên khách hàng</div>
                                    <div class="info-value">{appointment_data['customer_name']}</div>
                                </div>
                                <div class="info-item">
                                    <div class="info-label">Số điện thoại</div>
                                    <div class="info-value">{appointment_data.get('customer_phone', 'N/A')}</div>
                                </div>
                                <div class="info-item">
                                    <div class="info-label">Ngày hẹn</div>
                                    <div class="info-value">{appointment_data['appointment_date']}</div>
                                </div>
                                <div class="info-item">
                                    <div class="info-label">Trạng thái</div>
                                    <div class="info-value">✅ Đã xác nhận</div>
                                </div>
                            </div>
                        </div>
                        
                        <!-- Additional Information -->
                        <div class="highlight">
                            <div class="highlight-title">📝 Ghi chú bổ sung</div>
                            <div class="highlight-text">{appointment_data.get('other_info', 'Không có ghi chú bổ sung')}</div>
                        </div>
                        
                        <!-- Instructions -->
                        <div class="instructions">
                            <div class="instructions-title">📋 Hướng dẫn cho khách hàng</div>
                            <ul class="instructions-list">
                                <li>Vui lòng đến đúng giờ hẹn đã đặt</li>
                                <li>Mang theo giấy tờ tùy thân (CCCD/CMND)</li>
                                <li>Nếu có thay đổi, vui lòng liên hệ trước ít nhất 2 giờ</li>
                                <li>Tuân thủ các quy định an toàn của ngân hàng</li>
                            </ul>
                        </div>
                        
                        <!-- Contact Information -->
                        <div class="contact-info">
                            <div class="contact-title">📞 Thông tin liên hệ</div>
                            <div class="contact-details">
                                <strong>Hotline:</strong> 1900 1234<br>
                                <strong>Email:</strong> support@co-opbank.vn<br>
                                <strong>Giờ làm việc:</strong> 8:00 - 17:00 (Thứ 2 - Thứ 6)
                            </div>
                        </div>
                        
                        <div class="thank-you">
                            <strong>Trân trọng cảm ơn!</strong><br>
                            Chúng tôi rất mong được phục vụ bạn.
                        </div>
                    </div>
                    
                    <!-- Footer -->
                    <div class="footer">
                        <div class="footer-text">
                            <strong>Ngân hàng Hợp tác xã Việt Nam (Co-opBank)</strong><br>
                            Trụ sở chính: Tầng 4, tòa nhà N04 Hoàng Đạo Thúy, phường Yên Hòa, quận Cầu Giấy, Hà Nội
                        </div>
                        <div class="footer-links">
                            <a href="#">Trang chủ</a> |
                            <a href="#">Dịch vụ</a> |
                            <a href="#">Liên hệ</a>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Tạo message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            
            # Sử dụng HTML thay vì plain text
            msg.attach(MIMEText(html_body, 'html', 'utf-8'))
            
            # Gửi email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            
            text = msg.as_string()
            server.sendmail(self.sender_email, recipient_email, text)
            server.quit()
            
            log(f"Appointment confirmation sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            log(f"Failed to send appointment confirmation: {str(e)}", 'ERROR')
            return False
