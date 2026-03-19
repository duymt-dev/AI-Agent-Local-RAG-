# services/synonym_dict.py

# Dictionary đồng nghĩa: normalize từ khẩu ngữ về từ tiếng Việt chuẩn
# KHÔNG phụ thuộc vào từ cụ thể trong tài liệu - hoạt động với mọi tài liệu
SYNONYM_DICTIONARY = {
    # Liên hệ - normalize về "số điện thoại" (từ chung, không phụ thuộc tài liệu)
    "hotline": "số điện thoại",
    "đường dây nóng": "số điện thoại",
    "tổng đài": "số điện thoại",
    "phone": "số điện thoại",
    "sdt": "số điện thoại",
    # "số điện thoại" giữ nguyên (không normalize)
    # "số điện thoại liên hệ" giữ nguyên (không normalize - có thể tài liệu dùng "hotline")
    
    # Địa chỉ - normalize về "trụ sở" (từ chung)
    "văn phòng": "trụ sở",
    "văn phòng chính": "trụ sở",
    "headquarters": "trụ sở",
    "nơi làm việc": "trụ sở",
    # "trụ sở" giữ nguyên
    # "trụ sở chính" giữ nguyên (không normalize - có thể tài liệu dùng "trụ sở")
    
    # Lãi suất - normalize về "lãi suất" (từ chung)
    "lãi": "lãi suất",
    "lãi vay": "lãi suất",
    "mức lãi": "lãi suất",
    "interest rate": "lãi suất",
    # "lãi suất" giữ nguyên
    
    # Tiền gửi/Tiết kiệm - normalize về "tiền gửi" (từ chung)
    "gửi tiền": "tiền gửi",
    "deposit": "tiền gửi",
    "tiết kiệm": "tiền gửi",
    "savings": "tiền gửi",
    "gửi tiết kiệm": "tiền gửi",
    # "tiền gửi" giữ nguyên
    # "tiền gửi không kỳ hạn" giữ nguyên (cụm từ đặc biệt)
    # "tiền gửi có kỳ hạn" giữ nguyên (cụm từ đặc biệt)
    # "sổ tiết kiệm" giữ nguyên (cụm từ đặc biệt)
    
    # Vay vốn - normalize về "vay" (từ chung)
    "vay vốn": "vay",
    "vay tiền": "vay",
    "loan": "vay",
    "tín dụng": "vay",
    "credit": "vay",
    "khoản vay": "vay",
    "cho vay": "vay",
    # "vay" giữ nguyên
    
    # Tài khoản - normalize về "tài khoản" (từ chung)
    "account": "tài khoản",
    "tài khoản ngân hàng": "tài khoản",
    "số tài khoản": "tài khoản",
    # "tài khoản" giữ nguyên
    # "mở tài khoản" giữ nguyên (cụm từ đặc biệt)
    # "mở tài khoản thanh toán" giữ nguyên (cụm từ đặc biệt)
    
    # Chi nhánh - normalize về "chi nhánh" (từ chung)
    "phòng giao dịch": "chi nhánh",
    "điểm giao dịch": "chi nhánh",
    "branch": "chi nhánh",
    "chi nhánh ngân hàng": "chi nhánh",
    # "chi nhánh" giữ nguyên
    # "quầy giao dịch" giữ nguyên (cụm từ đặc biệt)
    
    # Website - normalize về "website" (từ chung)
    "trang web": "website",
    "site": "website",
    "địa chỉ website": "website",
    # "website" giữ nguyên
    
    # Tuyển dụng - normalize về "tuyển dụng" (từ chung)
    "tuyển nhân viên": "tuyển dụng",
    "recruitment": "tuyển dụng",
    "việc làm": "tuyển dụng",
    "job": "tuyển dụng",
    # "tuyển dụng" giữ nguyên
    
    # Ngân hàng số - normalize về "ngân hàng số" (từ chung)
    "internet banking": "ngân hàng số",
    "mobile banking": "ngân hàng số",
    "banking online": "ngân hàng số",
    "ngân hàng điện tử": "ngân hàng số",
    # "ngân hàng số" giữ nguyên
    
    # Thẻ - normalize về "thẻ" (từ chung)
    "thẻ thanh toán": "thẻ",
    "thẻ ngân hàng": "thẻ",
    "card": "thẻ",
    # "thẻ" giữ nguyên
    # "mất thẻ", "khóa thẻ", "mở lại thẻ" giữ nguyên (cụm từ đặc biệt)
    # "mã PIN" giữ nguyên (cụm từ đặc biệt)
    
    # Bảo lãnh - normalize về "bảo lãnh" (từ chung)
    "bảo lãnh ngân hàng": "bảo lãnh",
    "guarantee": "bảo lãnh",
    # "bảo lãnh" giữ nguyên
    
    # Dịch vụ khách hàng - normalize về "dịch vụ khách hàng" (từ chung)
    "CSKH": "dịch vụ khách hàng",
    "customer service": "dịch vụ khách hàng",
    "bộ phận khách hàng": "dịch vụ khách hàng",
    # "dịch vụ khách hàng" giữ nguyên
    
    # Nhà vệ sinh - normalize về "nhà vệ sinh" (từ chung)
    "toilet": "nhà vệ sinh",
    "WC": "nhà vệ sinh",
    "phòng vệ sinh": "nhà vệ sinh",
    # "nhà vệ sinh" giữ nguyên
    
    # ATM - normalize về "ATM" (từ chung)
    "atm": "ATM",
    "cây ATM": "ATM",
    "máy ATM": "ATM",
    "máy rút tiền": "ATM",
    # "ATM" giữ nguyên
    
    # Rút tiền - normalize về "rút tiền" (từ chung)
    "withdraw": "rút tiền",
    "rút": "rút tiền",
    # "rút tiền" giữ nguyên
    
    # Chuyển tiền - normalize về "chuyển tiền" (từ chung)
    "chuyển khoản": "chuyển tiền",
    "transfer": "chuyển tiền",
    "chuyển tiền nhanh": "chuyển tiền",
    "chuyển tiền liên ngân hàng": "chuyển tiền",
    # "chuyển tiền" giữ nguyên
    
    # Hạn mức - normalize về "hạn mức" (từ chung)
    "limit": "hạn mức",
    "hạn mức chuyển tiền": "hạn mức",
    "hạn mức giao dịch": "hạn mức",
    # "hạn mức" giữ nguyên
    
    # Phí - normalize về "phí" (từ chung)
    "fee": "phí",
    "chi phí": "phí",
    "phí giao dịch": "phí",
    "phí SMS Banking": "phí",
    # "phí" giữ nguyên
    
    # Tài sản đảm bảo - normalize về "tài sản đảm bảo" (từ chung)
    "tài sản thế chấp": "tài sản đảm bảo",
    "thế chấp": "tài sản đảm bảo",
    # "tài sản đảm bảo" giữ nguyên
    # "cầm cố" giữ nguyên (từ riêng)
    
    # Bảo hiểm - normalize về "bảo hiểm" (từ chung)
    "bảo hiểm tiền gửi": "bảo hiểm",
    "insurance": "bảo hiểm",
    # "bảo hiểm" giữ nguyên
    
    # Thấu chi - normalize về "thấu chi" (từ chung)
    "overdraft": "thấu chi",
    # "thấu chi" giữ nguyên
    
    # Thanh toán - normalize về "thanh toán" (từ chung)
    "thanh toán liên tỉnh": "thanh toán",
    "chuyển tiền liên tỉnh": "thanh toán",
    # "thanh toán" giữ nguyên
    # "tài trợ thương mại" giữ nguyên (cụm từ đặc biệt)
    
    # Đấu thầu - normalize về "đấu thầu" (từ chung)
    "tender": "đấu thầu",
    # "đấu thầu" giữ nguyên
    
    # Viết tắt - normalize về từ đầy đủ
    "QTDND": "Quỹ tín dụng nhân dân",
    "NHNN": "Ngân hàng Nhà nước",
    "CoopBank": "Co-opBank",
    "cô ốp bank": "Co-opBank",
    "copd anh ": "Co-opBank",

    # "Quỹ tín dụng nhân dân", "Ngân hàng Nhà nước", "Co-opBank" giữ nguyên
    
    # Đặt lịch - normalize về "đặt lịch hẹn" (từ chung)
    "lịch hẹn": "đặt lịch hẹn",
    "đặt lịch": "đặt lịch hẹn",
    "appointment": "đặt lịch hẹn",
    # "đặt lịch hẹn" giữ nguyên
    
    # Khảo sát - normalize về "khảo sát" (từ chung)
    "góp ý": "khảo sát",
    "đánh giá": "khảo sát",
    "survey": "khảo sát",
    # "khảo sát" giữ nguyên
}
