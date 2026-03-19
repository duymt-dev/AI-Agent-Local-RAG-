import random
from pathlib import Path

import pandas as pd


records = []
seen_questions = set()


def add_record(question: str, answer: str):
    question = question.strip()
    answer = answer.strip()
    if not question or not answer:
        return
    if question in seen_questions:
        return
    records.append({"Câu hỏi": question, "Trả lời": answer})
    seen_questions.add(question)


branches = [
    {
        "office": "Chi nhánh Hà Nội - Hoàn Kiếm",
        "address": "15 Hàng Bông, Hoàn Kiếm, Hà Nội",
        "hours": "8h00-17h30 từ thứ Hai đến thứ Sáu, sáng thứ Bảy 8h00-12h00",
        "phone": "024 3936 6262",
        "services": "tiền gửi cá nhân, SME, phát hành thẻ và tư vấn số hóa",
    },
    {
        "office": "Chi nhánh Hà Nội - Cầu Giấy",
        "address": "289 Trần Đăng Ninh, Cầu Giấy, Hà Nội",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "024 3765 8899",
        "services": "tiếp nhận hồ sơ vay, bảo lãnh và hỗ trợ doanh nghiệp vừa nhỏ",
    },
    {
        "office": "Chi nhánh Hà Nội - Long Biên",
        "address": "78 Nguyễn Văn Cừ, Long Biên, Hà Nội",
        "hours": "8h00-17h30 từ thứ Hai đến thứ Sáu",
        "phone": "024 3827 3636",
        "services": "giao dịch tiền mặt, đổi thẻ và tư vấn tín dụng bán lẻ",
    },
    {
        "office": "Chi nhánh Hà Nội - Đống Đa",
        "address": "56 Nguyễn Chí Thanh, Đống Đa, Hà Nội",
        "hours": "8h00-17h30 các ngày trong tuần",
        "phone": "024 3511 6868",
        "services": "dịch vụ tiền gửi doanh nghiệp, bảo lãnh và dịch vụ kiều hối",
    },
    {
        "office": "Chi nhánh Hà Nội - Hà Đông",
        "address": "12 Quang Trung, Hà Đông, Hà Nội",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "024 3311 6868",
        "services": "hỗ trợ tín dụng tiêu dùng, phát hành thẻ và nộp ngân sách",
    },
    {
        "office": "Chi nhánh TP.HCM - Quận 1",
        "address": "102 Nguyễn Huệ, Quận 1, TP.HCM",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu, sáng thứ Bảy đến 12h00",
        "phone": "028 3821 6868",
        "services": "giao dịch ngoại tệ, tư vấn doanh nghiệp FDI và huy động vốn",
    },
    {
        "office": "Chi nhánh TP.HCM - Phú Nhuận",
        "address": "15 Nguyễn Văn Trỗi, Phú Nhuận, TP.HCM",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "028 3999 2626",
        "services": "dịch vụ thanh toán quốc tế, quản lý dòng tiền và eBanking",
    },
    {
        "office": "Chi nhánh TP.HCM - Thủ Đức",
        "address": "88 Võ Văn Ngân, Thủ Đức, TP.HCM",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "028 3896 8686",
        "services": "giải ngân vay mua nhà, mở tài khoản doanh nghiệp và POS",
    },
    {
        "office": "Chi nhánh TP.HCM - Bình Thạnh",
        "address": "212 Điện Biên Phủ, Bình Thạnh, TP.HCM",
        "hours": "8h00-17h30 từ thứ Hai đến thứ Sáu",
        "phone": "028 3512 6868",
        "services": "dịch vụ ngân hàng ưu tiên, tiết kiệm số và tư vấn bảo hiểm",
    },
    {
        "office": "Chi nhánh Đà Nẵng",
        "address": "90 Lê Duẩn, quận Hải Châu, Đà Nẵng",
        "hours": "7h45-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0236 379 7979",
        "services": "tín dụng du lịch, dịch vụ ngoại hối và chuyển tiền quốc tế",
    },
    {
        "office": "Chi nhánh Hải Phòng",
        "address": "25 Điện Biên Phủ, quận Hồng Bàng, Hải Phòng",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0225 355 8585",
        "services": "vay đóng tàu, tài trợ xuất khẩu và quản lý tài khoản doanh nghiệp",
    },
    {
        "office": "Chi nhánh Quảng Ninh",
        "address": "52 Trần Hưng Đạo, Hạ Long, Quảng Ninh",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0203 382 8282",
        "services": "dịch vụ du lịch, thẻ du lịch và thu hộ dịch vụ cảng biển",
    },
    {
        "office": "Chi nhánh Thái Nguyên",
        "address": "102 Lương Ngọc Quyến, TP.Thái Nguyên",
        "hours": "7h45-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0208 385 1515",
        "services": "tín dụng nông nghiệp công nghệ cao và tiết kiệm lãi bậc thang",
    },
    {
        "office": "Chi nhánh Thanh Hóa",
        "address": "66 Trần Phú, TP.Thanh Hóa",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0237 372 7272",
        "services": "cho vay chuỗi giá trị nông nghiệp và bảo lãnh dự thầu",
    },
    {
        "office": "Chi nhánh Nghệ An",
        "address": "19 Quang Trung, TP.Vinh",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0238 383 1313",
        "services": "tư vấn ngoại tệ kiều hối và dịch vụ ngân hàng ưu tiên",
    },
    {
        "office": "Chi nhánh Huế",
        "address": "24 Hùng Vương, TP.Huế",
        "hours": "7h45-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0234 389 8989",
        "services": "dịch vụ du lịch, tài khoản ngoại tệ và hỗ trợ QR thanh toán",
    },
    {
        "office": "Chi nhánh Khánh Hòa",
        "address": "30 Trần Phú, TP.Nha Trang",
        "hours": "7h45-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0258 382 4242",
        "services": "vay khách sạn, thu hộ vé du lịch và phát hành POS không dây",
    },
    {
        "office": "Chi nhánh Bình Dương",
        "address": "22 Đại Lộ Bình Dương, TP.Thủ Dầu Một",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0274 389 3939",
        "services": "tín dụng doanh nghiệp FDI, trả lương hộ và quản lý dòng tiền",
    },
    {
        "office": "Chi nhánh Đồng Nai",
        "address": "45 Phạm Văn Thuận, TP.Biên Hòa",
        "hours": "8h00-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0251 391 1515",
        "services": "vay mua nhà, bảo lãnh thuế và dịch vụ kế toán tiền gửi",
    },
    {
        "office": "Chi nhánh Cần Thơ",
        "address": "128 Nguyễn Trãi, quận Ninh Kiều, Cần Thơ",
        "hours": "7h30-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0292 376 6767",
        "services": "tín dụng nông nghiệp, thiết bị POS và hỗ trợ chuỗi cung ứng",
    },
    {
        "office": "Chi nhánh An Giang",
        "address": "75 Trần Hưng Đạo, Long Xuyên",
        "hours": "7h30-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0296 394 9494",
        "services": "tín dụng hộ kinh doanh, dịch vụ kiều hối và phát hành thẻ ghi nợ",
    },
    {
        "office": "Chi nhánh Kiên Giang",
        "address": "20 Nguyễn Trung Trực, Rạch Giá",
        "hours": "7h30-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0297 381 8181",
        "services": "cho vay nuôi trồng thủy sản và cung cấp QR thanh toán chợ",
    },
    {
        "office": "Chi nhánh Sóc Trăng",
        "address": "68 Lê Lợi, TP.Sóc Trăng",
        "hours": "7h30-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0299 361 6161",
        "services": "hỗ trợ vốn lưu động hợp tác xã và phát hành thẻ trả trước",
    },
    {
        "office": "Chi nhánh Bạc Liêu",
        "address": "09 Trần Phú, TP.Bạc Liêu",
        "hours": "7h30-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0291 382 8282",
        "services": "tư vấn bảo hiểm liên kết, gửi tiết kiệm trực tuyến và thanh toán QR",
    },
    {
        "office": "Chi nhánh Bắc Ninh",
        "address": "123 Nguyễn Gia Thiều, TP.Bắc Ninh",
        "hours": "7h45-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0222 389 8989",
        "services": "dịch vụ trả lương hộ, tài trợ chuỗi cung ứng điện tử",
    },
    {
        "office": "Chi nhánh Bắc Giang",
        "address": "59 Hoàng Văn Thụ, TP.Bắc Giang",
        "hours": "7h45-17h00 từ thứ Hai đến thứ Sáu",
        "phone": "0204 382 5252",
        "services": "vay sản xuất nông nghiệp, thu hộ viện phí và dịch vụ kiều hối",
    },
]

for branch in branches:
    add_record(
        f"Chi nhánh {branch['office']} làm việc như thế nào?",
        f"{branch['office']} phục vụ khách từ {branch['hours']}. "
        f"Quý khách có thể đến tại {branch['address']} để thực hiện các giao dịch.",
    )
    add_record(
        f"Tôi muốn được chỉ đường đến {branch['office']}",
        f"Quý khách vui lòng đến {branch['address']}. Tại lễ tân sẽ có nhân viên hướng dẫn vào đúng quầy phù hợp.",
    )
    add_record(
        f"Liên hệ {branch['office']} qua số nào?",
        f"Số điện thoại hỗ trợ của {branch['office']} là {branch['phone']}. "
        f"Đường dây luôn sẵn sàng hỗ trợ lịch hẹn, tư vấn hồ sơ và các nhu cầu khẩn cấp.",
    )
    add_record(
        f"{branch['office']} có những dịch vụ gì nổi bật?",
        f"Tại {branch['office']} chúng tôi cung cấp {branch['services']}. "
        f"Nhân viên tư vấn luôn túc trực để giải đáp cụ thể từng nhu cầu.",
    )

atm_locations = [
    {
        "name": "ATM Co-opBank Nguyễn Huệ",
        "location": "sảnh tầng trệt 102 Nguyễn Huệ, Quận 1, TP.HCM",
        "services": "rút tiền, đổi PIN, in sao kê và nộp tiền mặt ban ngày",
        "open": "hoạt động 24/7, có bảo vệ hỗ trợ từ 7h00-22h00",
    },
    {
        "name": "ATM Co-opBank Vincom Bà Triệu",
        "location": "cổng Lý Triệu, Vincom Bà Triệu, Hai Bà Trưng, Hà Nội",
        "services": "rút tiền, chuyển khoản và thanh toán hóa đơn điện thoại",
        "open": "sẵn sàng 24/7",
    },
    {
        "name": "ATM Co-opBank Sân bay Nội Bài",
        "location": "ga đến T2, gần quầy taxi chính thức",
        "services": "rút tiền đa ngoại tệ, truy vấn số dư và khóa thẻ khẩn",
        "open": "24/7 với camera kép giám sát",
    },
    {
        "name": "ATM Co-opBank Sân bay Tân Sơn Nhất",
        "location": "ga quốc nội, khu vực cửa ra 2",
        "services": "rút tiền VNĐ, đổi PIN và thanh toán thẻ tín dụng",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Aeon Mall Hà Đông",
        "location": "tầng 1 khu West, cạnh quầy dịch vụ khách hàng",
        "services": "rút tiền, chuyển khoản và nộp tiền bằng phong bì",
        "open": "24/7, ánh sáng đầy đủ",
    },
    {
        "name": "ATM Co-opBank Vincom Thủ Đức",
        "location": "lối vào siêu thị Vinmart, Vincom Thủ Đức",
        "services": "rút tiền, thanh toán thẻ và in mini statement",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank ĐH Quốc gia TP.HCM",
        "location": "khu vực ký túc xá ĐHQG, phường Linh Trung",
        "services": "rút tiền, chuyển khoản nội bộ và đóng học phí",
        "open": "24/7, bảo vệ trực đến 22h00",
    },
    {
        "name": "ATM Co-opBank ĐH Bách Khoa Hà Nội",
        "location": "cổng Trần Đại Nghĩa, trường ĐH Bách Khoa",
        "services": "rút tiền, thanh toán học phí và in sao kê học phí",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Cầu Giấy",
        "location": "góc ngã tư Xuân Thủy - Cầu Giấy",
        "services": "rút tiền, chuyển khoản Napas và hỗ trợ Contactless",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Hoàn Kiếm",
        "location": "số 15 Hàng Bông, Hoàn Kiếm",
        "services": "rút tiền, đổi PIN và kiểm tra hạn mức",
        "open": "24/7 với nhân viên chăm sóc giữ máy sạch",
    },
    {
        "name": "ATM Co-opBank Đà Nẵng",
        "location": "90 Lê Duẩn, quận Hải Châu",
        "services": "rút tiền, thanh toán QR và truy vấn sổ vay",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Nha Trang",
        "location": "30 Trần Phú, TP.Nha Trang",
        "services": "rút tiền, nạp tiền điện thoại và chuyển khoản",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Cần Thơ",
        "location": "128 Nguyễn Trãi, quận Ninh Kiều",
        "services": "rút tiền, thanh toán hóa đơn và nộp tiền tiết kiệm",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Bắc Giang",
        "location": "59 Hoàng Văn Thụ, TP.Bắc Giang",
        "services": "rút tiền, truy vấn dư nợ vay và đổi PIN",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Thanh Hóa",
        "location": "66 Trần Phú, TP.Thanh Hóa",
        "services": "rút tiền, chuyển khoản và thanh toán bảo hiểm",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Quảng Ninh",
        "location": "52 Trần Hưng Đạo, Hạ Long",
        "services": "rút tiền, thanh toán vé tàu và đổi PIN",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Bình Dương",
        "location": "22 Đại Lộ Bình Dương, Thủ Dầu Một",
        "services": "rút tiền, thanh toán POS và in sao kê nhanh",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Đồng Nai",
        "location": "45 Phạm Văn Thuận, Biên Hòa",
        "services": "rút tiền, chuyển khoản liên ngân hàng",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Gia Lai",
        "location": "12 Trần Hưng Đạo, Pleiku",
        "services": "rút tiền, thanh toán tiền điện",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Lâm Đồng",
        "location": "18 Trần Phú, TP.Đà Lạt",
        "services": "rút tiền, đổi PIN và thanh toán phí du lịch",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Thừa Thiên Huế",
        "location": "24 Hùng Vương, TP.Huế",
        "services": "rút tiền, thanh toán QR và đóng học phí",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Kiên Giang",
        "location": "20 Nguyễn Trung Trực, Rạch Giá",
        "services": "rút tiền, đổi PIN và thanh toán tiền nước",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank An Giang",
        "location": "75 Trần Hưng Đạo, Long Xuyên",
        "services": "rút tiền, chuyển khoản và thu hộ học phí",
        "open": "24/7",
    },
    {
        "name": "ATM Co-opBank Bạc Liêu",
        "location": "09 Trần Phú, TP.Bạc Liêu",
        "services": "rút tiền, thanh toán QR và thanh toán bảo hiểm",
        "open": "24/7",
    },
]

for atm in atm_locations:
    add_record(
        f"ATM {atm['name']} nằm ở đâu?",
        f"ATM {atm['name']} đặt tại {atm['location']} để Quý khách tiện giao dịch bất kể thời gian nào.",
    )
    add_record(
        f"ATM {atm['name']} mở cửa lúc nào?",
        f"{atm['name']} {atm['open']}, camera và bảo vệ luôn túc trực để đảm bảo an toàn cho giao dịch của Quý khách.",
    )
    add_record(
        f"ATM {atm['name']} hỗ trợ những chức năng nào?",
        f"Tại {atm['name']} Quý khách có thể {atm['services']}. "
        f"Máy hỗ trợ thẻ Co-opBank và các thẻ Napas tương thích.",
    )

savings_products = [
    {
        "name": "Tiết kiệm Phát Lộc",
        "description": "lãi suất bậc thang, nhận lãi cuối kỳ, phù hợp tích lũy trung dài hạn",
        "min_amount": "1 triệu đồng",
        "terms": [3, 6, 9, 12, 18, 24],
        "rate_range": "từ 4,8% đến 6,6%/năm tùy kỳ hạn",
    },
    {
        "name": "Tiết kiệm Linh Hoạt 24/7",
        "description": "rút gốc từng phần trên ứng dụng, giữ nguyên lãi suất phần còn lại",
        "min_amount": "3 triệu đồng",
        "terms": [1, 3, 6, 9, 12],
        "rate_range": "từ 3,8% đến 6,1%/năm",
    },
    {
        "name": "Tiết kiệm Tương Lai Con",
        "description": "đóng góp định kỳ hàng tháng để tích lũy cho con",
        "min_amount": "500 nghìn đồng/tháng",
        "terms": [12, 24, 36, 60],
        "rate_range": "cộng thêm 0,2%/năm so với biểu niêm yết",
    },
    {
        "name": "Tiết kiệm Online 5 phút",
        "description": "mở hoàn toàn trên Mobile Banking, nhận lãi cao hơn quầy 0,2%",
        "min_amount": "100 nghìn đồng",
        "terms": [1, 3, 6, 12, 18],
        "rate_range": "từ 3,6% đến 6,4%/năm",
    },
    {
        "name": "Tiết kiệm Chủ động",
        "description": "có thể đặt lịch chuyển tiền tự động vào sổ",
        "min_amount": "2 triệu đồng",
        "terms": [3, 6, 9, 12, 24],
        "rate_range": "4,5%-6,5%/năm",
    },
    {
        "name": "Tiết kiệm Ưu Đãi Hưu Trí",
        "description": "dành cho khách hàng từ 55 tuổi, cộng thêm 0,3%/năm",
        "min_amount": "5 triệu đồng",
        "terms": [6, 9, 12, 18, 24, 36],
        "rate_range": "5,2%-6,8%/năm",
    },
    {
        "name": "Tiết kiệm Doanh nghiệp An Phát",
        "description": "kỳ hạn linh hoạt, cho phép cầm cố nhận tín dụng nhanh",
        "min_amount": "100 triệu đồng",
        "terms": [1, 3, 6, 12],
        "rate_range": "3,5%-5,8%/năm",
    },
    {
        "name": "Tiết kiệm Song Hành Bảo Hiểm",
        "description": "kết hợp ưu đãi phí khi tham gia bảo hiểm liên kết",
        "min_amount": "10 triệu đồng",
        "terms": [6, 12, 24, 36],
        "rate_range": "5,0%-6,5%/năm",
    },
    {
        "name": "Tiết kiệm Xanh",
        "description": "Co-opBank trích 0,05% gốc ủng hộ quỹ môi trường",
        "min_amount": "1 triệu đồng",
        "terms": [6, 12, 18, 24],
        "rate_range": "4,8%-6,4%/năm",
    },
    {
        "name": "Tiết kiệm Kinh doanh mùa vụ",
        "description": "cho phép rút gốc trước hạn miễn phạt nếu có hợp đồng thu mua nông sản",
        "min_amount": "20 triệu đồng",
        "terms": [3, 6, 9, 12],
        "rate_range": "4,2%-5,9%/năm",
    },
]

for product in savings_products:
    add_record(
        f"{product['name']} là sản phẩm gì?",
        f"{product['name']} {product['description']}. "
        f"Mức gửi tối thiểu là {product['min_amount']} với {product['terms']} tháng để Quý khách lựa chọn.",
    )
    for term in product["terms"]:
        add_record(
            f"Lãi suất {product['name']} kỳ {term} tháng là bao nhiêu?",
            f"Lãi suất tham chiếu của {product['name']} kỳ {term} tháng nằm trong khoảng {product['rate_range']}. "
            f"Lãi suất cụ thể cập nhật hằng ngày tại quầy và ứng dụng.",
        )
        add_record(
            f"Tôi cần bao nhiêu để mở {product['name']} kỳ {term} tháng?",
            f"Mức tối thiểu để mở {product['name']} kỳ {term} tháng là {product['min_amount']}. "
            f"Quý khách có thể gửi trực tuyến hoặc đến bất kỳ chi nhánh nào.",
        )
        add_record(
            f"Nếu rút trước hạn {product['name']} kỳ {term} tháng thì sao?",
            f"Khi rút trước hạn, phần gốc {product['name']} kỳ {term} tháng sẽ được tính theo lãi suất không kỳ hạn. "
            f"Phần còn lại vẫn giữ nguyên lãi nếu chưa rút.",
        )

loan_programs = [
    {
        "name": "Vay Mua Nhà An Cư",
        "target": "nhân viên có thu nhập ổn định muốn mua nhà, căn hộ",
        "rate": "chỉ từ 8,5%/năm cố định 12 tháng đầu",
        "tenor": "tối đa 25 năm",
        "max": "tối đa 85% giá trị tài sản bảo đảm",
        "docs": "CMND/CCCD, hộ khẩu, hợp đồng lao động và chứng từ tài sản",
    },
    {
        "name": "Vay Mua Ô Tô Linh Hoạt",
        "target": "khách hàng cá nhân mua xe gia đình hoặc xe dịch vụ",
        "rate": "từ 8,7%/năm cố định 12 tháng đầu",
        "tenor": "lên đến 8 năm",
        "max": "tài trợ tối đa 85% giá trị xe",
        "docs": "CMND/CCCD, hộ khẩu, chứng minh thu nhập và báo giá xe",
    },
    {
        "name": "Vay Tiêu Dùng Tín Chấp Nhanh24",
        "target": "nhân viên nhận lương qua Co-opBank",
        "rate": "từ 15%/năm trên dư nợ giảm dần",
        "tenor": "tối đa 60 tháng",
        "max": "gấp 12 lần thu nhập, tối đa 500 triệu đồng",
        "docs": "giấy tờ cá nhân và sao kê lương 3 tháng gần nhất",
    },
    {
        "name": "Vay Sản Xuất Nông Nghiệp",
        "target": "hợp tác xã và hộ sản xuất nông nghiệp",
        "rate": "ưu đãi từ 6,5%/năm theo chương trình tái cấp vốn",
        "tenor": "tới 36 tháng",
        "max": "tối đa 90% nhu cầu vốn theo phương án",
        "docs": "phương án sản xuất, hợp đồng tiêu thụ và hồ sơ pháp lý hộ",
    },
    {
        "name": "Vay Chuỗi Cung Ứng",
        "target": "doanh nghiệp SME trong chuỗi cung ứng bán lẻ, nông sản",
        "rate": "từ 7,8%/năm khi có hợp đồng đầu ra",
        "tenor": "tối đa 12 tháng mỗi vòng vốn",
        "max": "tối đa 20 tỷ đồng theo hạn mức luân chuyển",
        "docs": "báo cáo tài chính, hợp đồng bán hàng, chứng từ kho",
    },
    {
        "name": "Vay Tín Dụng Xanh",
        "target": "dự án năng lượng tái tạo, nông nghiệp công nghệ cao",
        "rate": "từ 7,2%/năm nhờ nguồn vốn ưu tiên",
        "tenor": "tối đa 12 năm",
        "max": "tùy theo dòng tiền dự án, có thể tới 70% vốn đầu tư",
        "docs": "báo cáo môi trường, giấy phép đầu tư, dự toán tổng mức",
    },
    {
        "name": "Vay Hộ Kinh Doanh Siêu Tốc",
        "target": "hộ kinh doanh có doanh thu ổn định tại chợ hoặc online",
        "rate": "từ 11%/năm thả nổi",
        "tenor": "tới 36 tháng",
        "max": "tối đa 2 tỷ đồng",
        "docs": "giấy đăng ký kinh doanh, sổ sách doanh thu hoặc sao kê",
    },
    {
        "name": "Vay Cầu Nối Thầu Công",
        "target": "doanh nghiệp xây lắp tham gia gói thầu nhà nước",
        "rate": "từ 8,2%/năm",
        "tenor": "tới 24 tháng",
        "max": "lên đến 80% giá trị hợp đồng trúng thầu",
        "docs": "quyết định trúng thầu, hợp đồng, bảo lãnh thực hiện",
    },
    {
        "name": "Vay Mua Máy Móc SME",
        "target": "doanh nghiệp sản xuất nhỏ đổi mới thiết bị",
        "rate": "từ 9%/năm với tài sản bảo đảm là chính máy móc",
        "tenor": "tối đa 7 năm",
        "max": "tối đa 85% giá trị máy",
        "docs": "hồ sơ pháp lý doanh nghiệp, báo giá, hợp đồng nhập",
    },
    {
        "name": "Vay Xuất Khẩu Linh Hoạt",
        "target": "doanh nghiệp xuất khẩu nông sản, thủy sản",
        "rate": "từ 7,4%/năm khi có LC hoặc hợp đồng ngoại",
        "tenor": "tối đa 12 tháng vòng vốn",
        "max": "tối đa 90% giá trị hợp đồng xuất khẩu",
        "docs": "hợp đồng ngoại thương, chứng từ kho, LC hoặc L/C",
    },
    {
        "name": "Vay Học Tập Ươm Mầm",
        "target": "phụ huynh cần tài trợ học phí trong nước và quốc tế",
        "rate": "từ 9,5%/năm",
        "tenor": "tối đa 10 năm",
        "max": "tối đa 500 triệu đồng",
        "docs": "hóa đơn học phí, CMND/CCCD, chứng minh thu nhập",
    },
    {
        "name": "Vay Bổ Sung Vốn Lưu Động",
        "target": "doanh nghiệp thương mại có dòng tiền luân chuyển nhanh",
        "rate": "từ 8,0%/năm",
        "tenor": "tối đa 12 tháng",
        "max": "tối đa 30 tỷ đồng theo hạn mức quay vòng",
        "docs": "báo cáo tài chính, hợp đồng đầu vào/đầu ra, hồ sơ pháp lý",
    },
]

for program in loan_programs:
    add_record(
        f"{program['name']} phù hợp với ai?",
        f"{program['name']} được thiết kế cho {program['target']}. "
        f"Co-opBank hỗ trợ tư vấn phương án vay ngay tại quầy hoặc qua kênh số.",
    )
    add_record(
        f"Lãi suất {program['name']} hiện thế nào?",
        f"{program['name']} áp dụng mức {program['rate']}. "
        f"Sau thời gian ưu đãi, lãi suất được điều chỉnh dựa trên biên độ thị trường.",
    )
    add_record(
        f"Tôi có thể vay bao nhiêu với {program['name']}?",
        f"{program['name']} cho phép vay {program['max']} với thời hạn {program['tenor']}. "
        f"Hạn mức cụ thể phụ thuộc dòng tiền và tài sản bảo đảm.",
    )
    add_record(
        f"Hồ sơ cần chuẩn bị cho {program['name']}",
        f"Quý khách cần {program['docs']}. "
        f"Nhân viên Co-opBank sẽ hỗ trợ kiểm tra và số hóa hồ sơ miễn phí.",
    )

channels = [
    {
        "name": "Co-opBank Mobile Banking",
        "auth": "xác thực FaceID/TouchID hoặc Smart OTP",
        "support": "ứng dụng chạy trên iOS 13+, Android 8+",
        "limit": "tối đa 1 tỷ đồng/ngày với khách hàng ưu tiên",
    },
    {
        "name": "Co-opBank Internet Banking",
        "auth": "xác thực Smart OTP hoặc chữ ký số",
        "support": "truy cập trình duyệt Chrome, Edge mới nhất",
        "limit": "tới 3 tỷ đồng/ngày cho tài khoản doanh nghiệp",
    },
    {
        "name": "Co-opBank Business One",
        "auth": "token rời + xác nhận email bảo mật",
        "support": "web app dành cho doanh nghiệp",
        "limit": "cấu hình hạn mức theo phân quyền kế toán",
    },
    {
        "name": "Quầy giao dịch thông minh Bambo",
        "auth": "xác thực CCCD chip hoặc mã OTP trên điện thoại",
        "support": "màn hình cảm ứng tại sảnh chi nhánh trọng điểm",
        "limit": "thực hiện được giao dịch tới 300 triệu đồng/giao dịch",
    },
]

use_cases = [
    {
        "activity": "thanh toán tiền điện EVN Hà Nội",
        "steps": "chọn Thanh toán > Hóa đơn > Điện > nhập mã khách hàng EVN",
        "sla": "giao dịch cập nhật tức thì lên hệ thống EVN",
    },
    {
        "activity": "thanh toán tiền điện lực miền Nam",
        "steps": "vào mục Thanh toán hóa đơn > Điện > EVN SPC",
        "sla": "hóa đơn được ghi nhận trong vòng 5 phút",
    },
    {
        "activity": "đóng tiền nước Sawaco",
        "steps": "chọn Thanh toán nước > Sawaco > nhập mã khách hàng 7 chữ số",
        "sla": "xác nhận ngay và gửi hóa đơn điện tử về email",
    },
    {
        "activity": "nộp cước Internet VNPT",
        "steps": "chọn Viễn thông > VNPT > điền mã hợp đồng",
        "sla": "cước được trừ trong vòng 2 phút",
    },
    {
        "activity": "nộp cước Viettel",
        "steps": "chọn Viễn thông > Viettel > nhập số thuê bao hoặc mã hợp đồng",
        "sla": "xác nhận SMS ngay sau khi hoàn tất",
    },
    {
        "activity": "thanh toán truyền hình K+",
        "steps": "chọn Giải trí > K+ > nhập mã thuê bao",
        "sla": "gói được mở lại sau tối đa 3 phút",
    },
    {
        "activity": "nộp học phí đại học",
        "steps": "chọn Giáo dục > tên trường > nhập mã sinh viên",
        "sla": "biên lai điện tử gửi vào email ngay lập tức",
    },
    {
        "activity": "đặt vé tàu hỏa",
        "steps": "vào mục Du lịch > Đường sắt Việt Nam > nhập mã đặt chỗ",
        "sla": "vé điện tử cấp trong 1 phút",
    },
    {
        "activity": "đặt vé máy bay Bamboo Airways",
        "steps": "chọn Du lịch > Hàng không > Bamboo Airways > nhập mã PNR",
        "sla": "vé được xác nhận ngay",
    },
    {
        "activity": "đóng phí bảo hiểm nhân thọ",
        "steps": "chọn Bảo hiểm > tên công ty > nhập mã hợp đồng",
        "sla": "biên lai được gửi qua email và ứng dụng trong 3 phút",
    },
    {
        "activity": "nộp tiền bảo hiểm xe",
        "steps": "chọn Bảo hiểm xe > doanh nghiệp bảo hiểm > nhập số hợp đồng",
        "sla": "giấy chứng nhận điện tử cập nhật ngay",
    },
    {
        "activity": "chuyển tiền học phí quốc tế",
        "steps": "chọn Chuyển tiền quốc tế > Điểm trường > điền IBAN/SWIFT",
        "sla": "tiền đến trường trong 1-2 ngày làm việc",
    },
    {
        "activity": "chuyển tiền sang ngân hàng khác bằng QR",
        "steps": "chọn Quét mã > quét VietQR của người nhận > nhập số tiền",
        "sla": "tiền tới ngay lập tức",
    },
    {
        "activity": "chuyển tiền bằng số thẻ ATM",
        "steps": "chọn Chuyển tiền > Qua số thẻ > nhập 16 số thẻ nhận",
        "sla": "xử lý trong vài giây qua Napas",
    },
    {
        "activity": "đóng thuế điện tử",
        "steps": "chọn Nộp thuế > Thuế nội địa > nhập mã số thuế",
        "sla": "cơ quan thuế ghi nhận trong vòng 5 phút",
    },
    {
        "activity": "nộp bảo hiểm xã hội",
        "steps": "chọn Nộp thuế/Phí > BHXH > nhập mã đơn vị",
        "sla": "cập nhật trạng thái trong ngày",
    },
    {
        "activity": "mở sổ tiết kiệm online",
        "steps": "chọn Tiết kiệm Online > chọn kỳ hạn > xác nhận Smart OTP",
        "sla": "sổ được tạo ngay với lãi suất ưu đãi",
    },
    {
        "activity": "đăng ký gói tài khoản ưu tiên",
        "steps": "chọn Dịch vụ > Gói tài khoản > chọn gói Elevate hoặc Prime",
        "sla": "kích hoạt trong 5 phút",
    },
    {
        "activity": "kích hoạt thẻ ghi nợ",
        "steps": "chọn Thẻ > Kích hoạt thẻ > nhập 6 số cuối",
        "sla": "thẻ dùng được ngay sau xác thực",
    },
    {
        "activity": "khóa thẻ tạm thời",
        "steps": "chọn Thẻ > Quản lý thẻ > Khóa tạm",
        "sla": "thẻ bị khóa ngay lập tức",
    },
    {
        "activity": "đăng ký Smart OTP",
        "steps": "chọn Cài đặt > Bảo mật > Đăng ký Smart OTP",
        "sla": "thiết lập xong trong 2 phút",
    },
    {
        "activity": "đổi hạn mức chuyển tiền",
        "steps": "chọn Cài đặt > Hạn mức > nhập hạn mức mới",
        "sla": "áp dụng ngay sau khi xác thực OTP",
    },
    {
        "activity": "tạo mã QR thu tiền",
        "steps": "chọn QR cá nhân > nhập số tiền > lưu hoặc chia sẻ",
        "sla": "mã QR tạo tức thì",
    },
    {
        "activity": "đặt lịch chuyển tiền định kỳ",
        "steps": "chọn Chuyển tiền > Định kỳ > thiết lập lịch",
        "sla": "hệ thống tự động chuyển đúng lịch đã đặt",
    },
    {
        "activity": "tra cứu sao kê 12 tháng",
        "steps": "chọn Tài khoản > Sao kê > chọn khoảng thời gian",
        "sla": "file PDF sẵn sàng tải ngay",
    },
    {
        "activity": "nạp tiền ví điện tử Momo",
        "steps": "chọn Ví điện tử > Momo > nhập số điện thoại",
        "sla": "ví cập nhật tức thì",
    },
    {
        "activity": "nạp tiền ví VNPAY",
        "steps": "chọn Ví điện tử > VNPAY > nhập số điện thoại đăng ký",
        "sla": "hoàn tất ngay sau xác thực OTP",
    },
    {
        "activity": "nạp tiền Viettel Money",
        "steps": "chọn Ví điện tử > Viettel Money > nhập số điện thoại",
        "sla": "tiền vào ví trong vài giây",
    },
    {
        "activity": "nạp tài khoản học trực tuyến",
        "steps": "chọn Giáo dục > nền tảng học > nhập mã học viên",
        "sla": "hệ thống kích hoạt ngay",
    },
    {
        "activity": "thanh toán phí dịch vụ y tế",
        "steps": "chọn Y tế > Bệnh viện > nhập mã hồ sơ",
        "sla": "biên lai điện tử phản hồi sau 3 phút",
    },
    {
        "activity": "gửi tiền tiết kiệm tích lũy",
        "steps": "chọn Tiết kiệm > Tích lũy > thiết lập số tiền góp định kỳ",
        "sla": "giao dịch ghi nhận ngay và tự động trích hàng tháng",
    },
    {
        "activity": "đăng ký vay trực tuyến",
        "steps": "chọn Vay vốn > chọn sản phẩm > tải hồ sơ",
        "sla": "có nhân viên gọi lại trong 4 giờ làm việc",
    },
    {
        "activity": "yêu cầu cấp lại PIN thẻ",
        "steps": "chọn Thẻ > Cấp lại PIN > xác thực Smart OTP",
        "sla": "PIN mới phát hành ngay và gửi về ứng dụng",
    },
]

for case in use_cases:
    for channel in channels:
        add_record(
            f"Tôi muốn {case['activity']} trên {channel['name']} thì làm thế nào?",
            f"Trên {channel['name']}, Quý khách {case['steps']}, sau đó xác nhận bằng {channel['auth']}. "
            f"Kết quả được xử lý {case['sla']}.",
        )
        add_record(
            f"Hạn mức {case['activity']} trên {channel['name']} là bao nhiêu?",
            f"Trên {channel['name']}, giao dịch {case['activity']} tuân theo hạn mức {channel['limit']}. "
            f"Nếu cần tăng thêm, Quý khách gửi yêu cầu trong mục Cài đặt > Hạn mức.",
        )

biller_services = [
    {"name": "EVN Hà Nội", "category": "tiền điện gia đình", "fee": "miễn phí", "cutoff": "trước 21h hằng ngày"},
    {"name": "EVN Hồ Chí Minh", "category": "tiền điện", "fee": "2.200 đồng/giao dịch", "cutoff": "22h"},
    {"name": "Sawaco", "category": "tiền nước", "fee": "miễn phí", "cutoff": "23h"},
    {"name": "Nước Hà Nội", "category": "tiền nước", "fee": "1.100 đồng/giao dịch", "cutoff": "22h"},
    {"name": "FPT Telecom", "category": "cước internet", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "VNPT Net", "category": "cước internet", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "Viettel Telecom", "category": "cước di động và internet", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "K+ truyền hình", "category": "truyền hình trả phí", "fee": "miễn phí", "cutoff": "23h"},
    {"name": "Netflix gift", "category": "giải trí", "fee": "2.200 đồng/giao dịch", "cutoff": "24/7"},
    {"name": "HBO Go", "category": "giải trí", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "Vé tàu VNR", "category": "đặt vé tàu", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "Vé xe khách Vexere", "category": "đặt vé xe", "fee": "1% giá trị vé", "cutoff": "22h"},
    {"name": "Bảo hiểm Bảo Việt", "category": "bảo hiểm nhân thọ", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "Bảo hiểm PTI", "category": "bảo hiểm xe", "fee": "miễn phí", "cutoff": "21h"},
    {"name": "Học phí ĐH Kinh tế Quốc dân", "category": "học phí", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "Học phí ĐH Bách Khoa TP.HCM", "category": "học phí", "fee": "miễn phí", "cutoff": "24/7"},
    {"name": "Thuế nội địa", "category": "nộp thuế", "fee": "miễn phí", "cutoff": "17h ngày làm việc"},
    {"name": "Thuế xuất nhập khẩu", "category": "nộp thuế", "fee": "miễn phí", "cutoff": "15h ngày làm việc"},
    {"name": "Bảo hiểm xã hội", "category": "đóng BHXH", "fee": "miễn phí", "cutoff": "17h"},
    {"name": "Học phí phổ thông VNEDU", "category": "học phí", "fee": "miễn phí", "cutoff": "24/7"},
]

for biller in biller_services:
    for channel in channels:
        add_record(
            f"Làm sao thanh toán {biller['category']} của {biller['name']} trên {channel['name']}?",
            f"Trên {channel['name']}, Quý khách vào mục Thanh toán, chọn {biller['category']} và tìm {biller['name']}. "
            f"Nhập mã khách hàng rồi xác nhận bằng {channel['auth']}.",
        )
        add_record(
            f"Phí thanh toán {biller['name']} trên {channel['name']} là bao nhiêu?",
            f"Giao dịch {biller['name']} trên {channel['name']} áp dụng mức {biller['fee']}. "
            f"Nếu thanh toán sau {biller['cutoff']} sẽ được xử lý vào ngày làm việc kế tiếp.",
        )
        add_record(
            f"Tôi muốn biết thời gian cập nhật khi trả {biller['name']} trên {channel['name']}",
            f"Giao dịch {biller['name']} được Co-opBank chuyển ngay, hệ thống ghi nhận trước {biller['cutoff']}. "
            f"Quý khách sẽ nhận SMS xác nhận khi hoàn tất.",
        )

card_products = [
    {
        "name": "Thẻ tín dụng Co-opBank Lifestyle",
        "benefit": "hoàn tiền 5% cho siêu thị và 2% cho mua sắm online",
        "fee": "miễn phí năm đầu, từ năm thứ hai 300.000 đồng",
        "income": "tối thiểu 8 triệu đồng/tháng",
    },
    {
        "name": "Thẻ tín dụng Co-opBank Travel Pro",
        "benefit": "tặng 1.000 dặm BayLotus mỗi 20 triệu đồng chi tiêu",
        "fee": "900.000 đồng/năm",
        "income": "từ 15 triệu đồng/tháng hoặc số dư tiết kiệm 100 triệu đồng",
    },
    {
        "name": "Thẻ tín dụng Co-opBank Platinum",
        "benefit": "phòng chờ thương gia và bảo hiểm du lịch 10 tỷ",
        "fee": "1.200.000 đồng/năm",
        "income": "tối thiểu 20 triệu đồng/tháng",
    },
    {
        "name": "Thẻ tín dụng Co-opBank Green",
        "benefit": "hoàn 3% chi tiêu tại cửa hàng xanh, miễn phí thường niên nếu dùng QR",
        "fee": "350.000 đồng/năm",
        "income": "5 triệu đồng/tháng",
    },
    {
        "name": "Thẻ ghi nợ quốc tế Co-opBank Premier",
        "benefit": "miễn phí rút tiền toàn hệ thống Co-opBank và hoàn phí chuyển đổi ngoại tệ 50%",
        "fee": "miễn phí phát hành, phí thường niên 100.000 đồng",
        "income": "chỉ cần có tài khoản thanh toán",
    },
    {
        "name": "Thẻ ghi nợ nội địa Co-opBank Napas",
        "benefit": "miễn phí rút tiền tại hơn 20.000 ATM Napas",
        "fee": "miễn phí phát hành, phí thường niên 66.000 đồng",
        "income": "không yêu cầu chứng minh thu nhập",
    },
    {
        "name": "Thẻ trả trước Co-opBank Gift",
        "benefit": "nạp tối đa 500 triệu, tặng phong bì điện tử đẹp mắt",
        "fee": "phí phát hành 50.000 đồng",
        "income": "chỉ cần CMND/CCCD",
    },
    {
        "name": "Thẻ doanh nghiệp Co-opBank Corporate",
        "benefit": "phân bổ hạn mức cho từng nhân viên, sao kê hợp nhất",
        "fee": "2.000.000 đồng/thẻ/năm",
        "income": "doanh nghiệp có doanh thu tối thiểu 10 tỷ/năm",
    },
    {
        "name": "Thẻ đồng thương hiệu Co-opBank - Saigontourist",
        "benefit": "giảm 15% dịch vụ du lịch và tặng voucher khách sạn",
        "fee": "600.000 đồng/năm",
        "income": "từ 12 triệu đồng/tháng",
    },
    {
        "name": "Thẻ tín dụng Co-opBank Cash+",
        "benefit": "rút tiền tại ATM với phí chỉ 1%, miễn lãi tối đa 55 ngày",
        "fee": "500.000 đồng/năm",
        "income": "từ 7 triệu đồng/tháng",
    },
    {
        "name": "Thẻ tín dụng Co-opBank Student",
        "benefit": "hoàn 10% phí thi TOEIC/IELTS và miễn phí thường niên",
        "fee": "miễn phí thường niên, hạn mức 20 triệu đồng",
        "income": "chỉ cần bảo lãnh phụ huynh hoặc sổ tiết kiệm 30 triệu đồng",
    },
    {
        "name": "Thẻ tín dụng Co-opBank Health",
        "benefit": "trả góp 0% tại 50 bệnh viện, hoàn 5% phí bảo hiểm",
        "fee": "700.000 đồng/năm",
        "income": "từ 9 triệu đồng/tháng",
    },
]

for card in card_products:
    add_record(
        f"Lợi ích của {card['name']} là gì?",
        f"{card['name']} mang lại {card['benefit']}, giúp Quý khách tối ưu chi tiêu mỗi ngày.",
    )
    add_record(
        f"Phí thường niên của {card['name']} bao nhiêu?",
        f"{card['name']} áp dụng phí {card['fee']}. Co-opBank thường xuyên có chương trình miễn phí theo doanh số.",
    )
    add_record(
        f"Điều kiện mở {card['name']}",
        f"Để phát hành {card['name']}, Quý khách cần chứng minh thu nhập {card['income']} hoặc sổ tiết kiệm đảm bảo.",
    )
    add_record(
        f"Mất bao lâu để nhận {card['name']}?",
        f"Sau khi hồ sơ {card['name']} được duyệt, thẻ in trong 3-5 ngày làm việc và có thể nhận tại chi nhánh hoặc gửi tận nhà.",
    )

insurance_packages = [
    {"name": "Bảo hiểm sức khỏe Vững Tâm", "coverage": "chi trả viện phí đến 1 tỷ/năm", "partner": "Bảo hiểm Bảo Việt"},
    {"name": "Bảo hiểm ung thư An Khang", "coverage": "chi trả tới 500 triệu khi chẩn đoán ung thư", "partner": "Bảo hiểm PVI"},
    {"name": "Bảo hiểm tai nạn Toàn Diện", "coverage": "bảo vệ 24/7 trên toàn cầu tới 2 tỷ", "partner": "PTI"},
    {"name": "Bảo hiểm du lịch Toàn Cầu", "coverage": "bảo hiểm hành lý và y tế 2,5 tỷ", "partner": "VNI"},
    {"name": "Bảo hiểm khoản vay Shield", "coverage": "trả thay ngân hàng số dư vay khi rủi ro", "partner": "FWD"},
    {"name": "Bảo hiểm nhân thọ An Phú", "coverage": "quyền lợi bảo vệ đến 2 tỷ và tiết kiệm song hành", "partner": "MB Ageas"},
    {"name": "Bảo hiểm nhà ở HomeSecure", "coverage": "bảo vệ tài sản và trách nhiệm dân sự 5 tỷ", "partner": "Bảo Minh"},
    {"name": "Bảo hiểm xe ô tô DriveSafe", "coverage": "bảo vệ vật chất xe và trách nhiệm bên thứ ba", "partner": "Bảo hiểm BSH"},
]

for ins in insurance_packages:
    add_record(
        f"{ins['name']} do ai cung cấp?",
        f"{ins['name']} là sản phẩm hợp tác giữa Co-opBank và {ins['partner']}, giúp Quý khách mua nhanh tại quầy.",
    )
    add_record(
        f"{ins['name']} bảo vệ những gì?",
        f"{ins['name']} {ins['coverage']}. Quý khách có thể chọn đóng phí một lần hoặc theo năm.",
    )
    add_record(
        f"Cách tham gia {ins['name']}",
        f"Quý khách đăng ký {ins['name']} ngay trên ứng dụng hoặc tại chi nhánh. "
        f"Nhân viên sẽ thu thập thông tin sức khỏe cơ bản và phát hành trong ngày.",
    )

security_tips = [
    {"topic": "Smart OTP", "tip": "không chia sẻ mã OTP, chỉ nhập trên app chính thức", "react": "khóa tạm thẻ và gọi 1900545554"},
    {"topic": "mã QR giả", "tip": "luôn kiểm tra tên người nhận trước khi chuyển", "react": "báo ngay cho Co-opBank nếu phát hiện QR lạ"},
    {"topic": "gọi điện giả danh", "tip": "Co-opBank không bao giờ yêu cầu cung cấp OTP qua điện thoại", "react": "kết thúc cuộc gọi và báo tổng đài"},
    {"topic": "email lừa đảo", "tip": "kiểm tra tên miền email .coopbank.vn và không bấm link lạ", "react": "chụp màn hình gửi đến chonglua@coopbank.vn"},
    {"topic": "cho vay trực tuyến", "tip": "không chuyển phí thẩm định khi chưa xác minh đơn vị", "react": "gọi hotline để xác nhận chương trình ưu đãi"},
    {"topic": "thanh toán POS", "tip": "yêu cầu nhân viên đưa máy POS để tự nhập PIN", "react": "nhắn tin khóa thẻ nếu nghi ngờ lộ PIN"},
    {"topic": "wifi công cộng", "tip": "tránh đăng nhập Internet Banking trên wifi không bảo mật", "react": "dùng 4G hoặc VPN đáng tin cậy"},
    {"topic": "ứng dụng giả", "tip": "tải Co-opBank Mobile từ App Store/CH Play chính thức", "react": "gỡ ứng dụng lạ và đổi mật khẩu"},
    {"topic": "USB lạ", "tip": "không cắm USB không rõ nguồn gốc vào máy tính đăng nhập eBanking", "react": "sử dụng máy được cài antivirus"},
    {"topic": "mất điện thoại", "tip": "khóa ứng dụng ngay trên Internet Banking", "react": "liên hệ tổng đài để vô hiệu hóa thiết bị cũ"},
    {"topic": "chia sẻ thiết bị", "tip": "luôn đăng xuất và không lưu mật khẩu trên trình duyệt dùng chung", "react": "kích hoạt xác thực hai lớp"},
    {"topic": "mạng xã hội", "tip": "không công khai thông tin thẻ hoặc sao kê trên mạng xã hội", "react": "báo cáo ngay khi thông tin bị phát tán"},
]

for tip in security_tips:
    add_record(
        f"Làm sao an toàn với {tip['topic']}?",
        f"Để an toàn với {tip['topic']}, Quý khách {tip['tip']}. "
        f"Các cảnh báo mới sẽ được Co-opBank gửi qua email và app.",
    )
    add_record(
        f"Nếu nghi ngờ rủi ro liên quan {tip['topic']} thì làm gì?",
        f"Khi nghi ngờ rủi ro {tip['topic']}, Quý khách {tip['react']} để ngân hàng hỗ trợ kịp thời.",
    )
    add_record(
        f"Co-opBank hỗ trợ gì để phòng tránh {tip['topic']}?",
        f"Co-opBank triển khai cảnh báo thời gian thực và khóa kênh ngay khi phát hiện dấu hiệu {tip['topic']}. "
        f"Ứng dụng luôn nhắc Quý khách cập nhật phiên bản mới nhất.",
    )

business_packages = [
    {"name": "Gói Co-opBiz Start", "target": "doanh nghiệp mới thành lập dưới 2 năm", "benefit": "miễn phí quản lý tài khoản và 30 giao dịch chuyển khoản/tháng"},
    {"name": "Gói Co-opBiz Growth", "target": "SME doanh thu 20-100 tỷ/năm", "benefit": "giảm 30% phí bảo lãnh và cung cấp hạn mức thấu chi"},
    {"name": "Gói Co-opBiz Export", "target": "doanh nghiệp xuất khẩu", "benefit": "miễn phí bộ chứng từ LC đầu tiên và ưu đãi tỷ giá 10 điểm"},
    {"name": "Gói Co-opBiz Agri", "target": "hợp tác xã nông nghiệp", "benefit": "lãi suất vay ưu tiên và miễn phí thu hộ tiền hàng"},
    {"name": "Gói Co-opBiz Retail", "target": "chuỗi cửa hàng bán lẻ", "benefit": "tặng máy POS, hoàn phí thanh toán QR"},
    {"name": "Gói Co-opBiz Payroll", "target": "doanh nghiệp trả lương qua ngân hàng", "benefit": "miễn phí chuyển lương và hỗ trợ vay tiêu dùng cho nhân viên"},
    {"name": "Gói Co-opBiz Hospitality", "target": "khách sạn và khu nghỉ dưỡng", "benefit": "giảm phí POS, ưu tiên vay ngắn hạn mùa cao điểm"},
    {"name": "Gói Co-opBiz Education", "target": "trường học ngoài công lập", "benefit": "miễn phí thu học phí trực tuyến và cổng QR trong khuôn viên"},
    {"name": "Gói Co-opBiz Logistics", "target": "doanh nghiệp logistics và kho bãi", "benefit": "cấp hạn mức bảo lãnh nhanh và trả góp thiết bị"},
    {"name": "Gói Co-opBiz Pharma", "target": "chuỗi dược phẩm", "benefit": "giảm 40% phí thu hộ và hỗ trợ vốn quay vòng"},
    {"name": "Gói Co-opBiz FDI", "target": "doanh nghiệp vốn nước ngoài", "benefit": "tư vấn thuế, mở tài khoản ngoại tệ đa dạng"},
    {"name": "Gói Co-opBiz Franchise", "target": "chuỗi nhượng quyền", "benefit": "thiết kế giải pháp thu hộ tự động và POS không dây"},
]

for pkg in business_packages:
    add_record(
        f"Gói {pkg['name']} phù hợp với đối tượng nào?",
        f"{pkg['name']} được tối ưu cho {pkg['target']}, đi kèm quản lý tài khoản chuyên biệt.",
    )
    add_record(
        f"{pkg['name']} mang lại lợi ích gì?",
        f"Gói {pkg['name']} giúp {pkg['benefit']}, giúp doanh nghiệp tiết kiệm chi phí vận hành.",
    )
    add_record(
        f"Cách đăng ký gói {pkg['name']}",
        f"Doanh nghiệp chỉ cần liên hệ quản lý khách hàng hoặc đăng ký trên Business One để kích hoạt {pkg['name']} trong 1 ngày làm việc.",
    )

trade_services = [
    {"name": "LC nhập khẩu", "time": "trong 24 giờ sau khi nhận hồ sơ đầy đủ", "note": "chấp nhận chứng từ điện tử"},
    {"name": "LC xuất khẩu", "time": "xác nhận trong 12 giờ làm việc", "note": "phí cạnh tranh và hỗ trợ đàm phán điều khoản"},
    {"name": "nhờ thu D/P", "time": "xử lý trong 1 ngày", "note": "thông báo qua email và SMS"},
    {"name": "nhờ thu D/A", "time": "xử lý trong 2 ngày", "note": "hỗ trợ theo dõi lịch thanh toán"},
    {"name": "bảo lãnh dự thầu", "time": "phát hành trong 4 giờ", "note": "nhận bản mềm có chữ ký số"},
    {"name": "bảo lãnh thực hiện hợp đồng", "time": "trong ngày", "note": "cho phép ký quỹ linh hoạt"},
    {"name": "tài trợ trước xuất khẩu", "time": "giải ngân trong 2 ngày", "note": "lãi suất ưu đãi khi có đơn hàng ngoại"},
    {"name": "chiết khấu bộ chứng từ", "time": "hoàn tất trong 1 ngày", "note": "tỷ lệ chiết khấu lên đến 90%"},
    {"name": "bao thanh toán trong nước", "time": "phê duyệt 8 giờ", "note": "không cần tài sản bảo đảm"},
    {"name": "bao thanh toán quốc tế", "time": "phê duyệt 2 ngày", "note": "liên kết với các tổ chức tài chính quốc tế"},
]

for service in trade_services:
    add_record(
        f"Dịch vụ {service['name']} mất bao lâu?",
        f"Co-opBank xử lý {service['name']} {service['time']}, đảm bảo tiến độ giao dịch thương mại.",
    )
    add_record(
        f"Ưu điểm của {service['name']} tại Co-opBank?",
        f"Dịch vụ {service['name']} {service['note']} và có đội ngũ chuyên viên chuyên trách ngoại thương.",
    )
    add_record(
        f"Hồ sơ cần cho {service['name']}",
        f"Hồ sơ {service['name']} gồm hợp đồng thương mại, chứng minh năng lực pháp lý và các chứng từ liên quan theo yêu cầu của Co-opBank.",
    )

fx_services = [
    {"pair": "USD/VND", "benefit": "tỷ giá cạnh tranh và cập nhật từng phút"},
    {"pair": "EUR/VND", "benefit": "hỗ trợ đặt lệnh kỳ hạn bảo vệ rủi ro"},
    {"pair": "JPY/VND", "benefit": "phù hợp doanh nghiệp nhập khẩu linh kiện"},
    {"pair": "CNY/VND", "benefit": "kênh thanh toán nhanh qua hệ thống ngân hàng Trung Quốc"},
    {"pair": "SGD/VND", "benefit": "báo giá riêng cho giao dịch trên 500.000 đô-la Singapore"},
    {"pair": "AUD/VND", "benefit": "hỗ trợ chuyển tiền học phí Úc ưu đãi 5 điểm"},
    {"pair": "GBP/VND", "benefit": "đặt lịch chuyển tiền định kỳ trả học phí UK"},
    {"pair": "KRW/VND", "benefit": "tư vấn hạn mức thanh toán hợp đồng gia công"},
    {"pair": "THB/VND", "benefit": "thanh toán đơn du lịch và nhập khẩu nông sản nhanh"},
    {"pair": "CAD/VND", "benefit": "xử lý chứng từ chuyển tiền định cư Canada nhanh"},
]

for fx in fx_services:
    add_record(
        f"Tôi muốn giao dịch ngoại tệ {fx['pair']} tại Co-opBank",
        f"Co-opBank cung cấp {fx['pair']} với {fx['benefit']}. Quý khách có thể đặt lệnh qua hotline ngoại hối hoặc Business One.",
    )
    add_record(
        f"Cách đặt lệnh kỳ hạn {fx['pair']}",
        f"Để đặt lệnh kỳ hạn {fx['pair']}, Quý khách ký hợp đồng khung ngoại hối và thông báo nhu cầu tối thiểu trước 1 ngày làm việc.",
    )
    add_record(
        f"Hạn mức giao dịch {fx['pair']} là bao nhiêu?",
        f"Hạn mức {fx['pair']} được cấp theo nhu cầu và báo cáo dòng tiền của doanh nghiệp. Khách hàng cá nhân tuân thủ quy định quản lý ngoại hối.",
    )

support_topics = [
    {"topic": "khóa thẻ khẩn cấp", "method": "qua ứng dụng, tổng đài 1900545554 hoặc trực tiếp chi nhánh"},
    {"topic": "cập nhật thông tin cá nhân", "method": "đăng nhập ứng dụng và tải CCCD bản mới hoặc đến quầy"},
    {"topic": "tra cứu lịch sử giao dịch", "method": "xem trên app hoặc yêu cầu sao kê điện tử"},
    {"topic": "thay đổi hạn mức thấu chi", "method": "gửi yêu cầu trên Business One và bổ sung báo cáo tài chính"},
    {"topic": "gia hạn khoản vay", "method": "liên hệ quản lý khách hàng và cung cấp kế hoạch trả nợ mới"},
    {"topic": "khiếu nại giao dịch POS", "method": "gửi số hóa đơn và ảnh biên lai qua email cskh@coopbank.vn"},
    {"topic": "đăng ký dịch vụ eTax", "method": "ký hợp đồng điện tử và kích hoạt token chữ ký số"},
    {"topic": "hủy đăng ký SMS Banking", "method": "thực hiện trên ứng dụng trong mục Tiện ích"},
    {"topic": "kích hoạt tài khoản số đẹp", "method": "chọn số trên app, xác nhận phí duy trì theo bảng giá"},
    {"topic": "đặt lịch giao dịch tại quầy", "method": "đặt trên ứng dụng hoặc trực tiếp trên kiosk Bambo"},
    {"topic": "đăng ký khách hàng ưu tiên", "method": "duy trì số dư bình quân 1 tỷ đồng hoặc tổng phí dịch vụ 50 triệu/năm"},
    {"topic": "góp ý chất lượng phục vụ", "method": "thực hiện khảo sát trực tuyến hoặc quét mã QR tại sảnh"},
]

for topic in support_topics:
    add_record(
        f"Tôi cần {topic['topic']} thì làm sao?",
        f"Quý khách có thể thực hiện {topic['topic']} thông qua {topic['method']}. "
        f"Hệ thống sẽ gửi thông báo khi hoàn tất.",
    )
    add_record(
        f"Co-opBank mất bao lâu để xử lý {topic['topic']}?",
        f"Thời gian xử lý {topic['topic']} thường trong 4 giờ làm việc, các trường hợp khẩn có thể gọi hotline để ưu tiên.",
    )
    add_record(
        f"Có mất phí khi {topic['topic']} không?",
        f"Hầu hết yêu cầu {topic['topic']} đều miễn phí. Nếu phát sinh phí, hệ thống sẽ thông báo rõ trước khi Quý khách xác nhận.",
    )

investment_products = [
    {"name": "Chứng chỉ tiền gửi 18 tháng", "rate": "7,4%/năm", "note": "có thể cầm cố tại Co-opBank"},
    {"name": "Chứng chỉ tiền gửi 24 tháng", "rate": "7,6%/năm", "note": "chi trả lãi định kỳ 6 tháng"},
    {"name": "Trái phiếu doanh nghiệp xanh", "rate": "7,8%/năm", "note": "kỳ hạn 3 năm, tối thiểu 100 triệu"},
    {"name": "Gói tiết kiệm tích lũy vàng", "rate": "liên kết giá vàng SJC", "note": "đóng góp bằng VND, rút bằng vàng"},
    {"name": "Tiền gửi ngoại tệ USD", "rate": "0,5%-1,5%/năm", "note": "áp dụng cho khách hàng ưu tiên"},
    {"name": "Gói đầu tư linh hoạt", "rate": "lợi tức theo quỹ mở đối tác", "note": "có thể bán lại sau 7 ngày"},
    {"name": "Tiết kiệm tích lũy số", "rate": "cao hơn 0,3% khi góp tự động", "note": "cho phép thay đổi ngày góp"},
    {"name": "Tiền gửi có kỳ hạn bước nhảy", "rate": "tăng thêm 0,1% mỗi quý", "note": "tối thiểu 5 triệu đồng"},
    {"name": "Gói đầu tư ESG", "rate": "lợi tức dựa trên danh mục xanh", "note": "báo cáo tác động định kỳ"},
    {"name": "Tài khoản đa tiền tệ", "rate": "linh hoạt theo từng loại tiền", "note": "quản lý trong một tài khoản duy nhất"},
]

for inv in investment_products:
    add_record(
        f"{inv['name']} có lợi thế gì?",
        f"{inv['name']} mang lại lợi tức {inv['rate']} và {inv['note']}. "
        f"Quý khách có thể mở tại quầy hoặc trên kênh số.",
    )
    add_record(
        f"Cách mở {inv['name']}",
        f"Để mở {inv['name']}, chuẩn bị CMND/CCCD và nguồn tiền hợp pháp. "
        f"Co-opBank hỗ trợ ký số nếu Quý khách ở xa.",
    )
    add_record(
        f"Có thể tất toán trước hạn {inv['name']} không?",
        f"{inv['name']} cho phép tất toán trước hạn theo quy định từng sản phẩm. "
        f"Lãi suất áp dụng sẽ chuyển sang mức không kỳ hạn khi rút sớm.",
    )

youth_programs = [
    {"name": "Tài khoản Số đẹp học sinh", "benefit": "miễn phí chuyển khoản dưới 50 triệu/tháng"},
    {"name": "Gói tiết kiệm học đường", "benefit": "tặng thêm 0,2% lãi và quà sinh nhật"},
    {"name": "Thẻ sinh viên Smart ID", "benefit": "điểm danh và thanh toán canteen bằng một thẻ"},
    {"name": "Ví học phí EduPay", "benefit": "nhắc lịch đóng học, chia sẻ với phụ huynh"},
    {"name": "Chương trình Mentor tài chính", "benefit": "huấn luyện viên tài chính miễn phí 6 tháng"},
    {"name": "Gói vay học tập 0% phí", "benefit": "miễn phí trả nợ trước hạn, linh hoạt lịch trả"},
    {"name": "Học bổng Co-opBank Future", "benefit": "tài trợ 20 triệu/năm cho sinh viên xuất sắc"},
    {"name": "Workshop quản lý tiền tiêu vặt", "benefit": "đào tạo kỹ năng lập ngân sách cho học sinh"},
    {"name": "Ưu đãi mua laptop liên kết", "benefit": "trả góp 0% với đối tác công nghệ"},
    {"name": "Thử thách tiết kiệm 52 tuần", "benefit": "hoàn tiền 1% khi hoàn thành mục tiêu tích lũy"},
]

for program in youth_programs:
    add_record(
        f"Chương trình {program['name']} có gì đặc biệt?",
        f"{program['name']} mang lại {program['benefit']} giúp giới trẻ hình thành thói quen tài chính lành mạnh.",
    )
    add_record(
        f"Làm sao đăng ký {program['name']}?",
        f"Quý khách đăng ký {program['name']} trên ứng dụng hoặc tại phòng giao dịch gần nhất, chỉ cần CCCD học sinh/sinh viên.",
    )
    add_record(
        f"Đối tượng nào tham gia {program['name']}?",
        f"{program['name']} phù hợp học sinh, sinh viên hoặc phụ huynh muốn quản lý tài chính học đường.",
    )

csr_initiatives = [
    {"name": "Hành trình trồng 1 triệu cây xanh", "impact": "trồng cây tại 20 tỉnh", "role": "khách hàng gửi tiết kiệm Xanh góp 0,05%"},
    {"name": "Quỹ học bổng Bước chân vào đại học", "impact": "hỗ trợ học phí cho 1.000 tân sinh viên", "role": "mỗi giao dịch QR đóng góp 1.000 đồng"},
    {"name": "Ngày Chủ nhật Xanh cùng Co-opBank", "impact": "dọn rác bãi biển và tái chế rác thải nhựa", "role": "tình nguyện viên và khách hàng cùng tham gia"},
    {"name": "Ánh sáng vùng cao", "impact": "tài trợ hệ thống điện mặt trời cho trường nội trú", "role": "trích 5.000 đồng mỗi tài khoản số đẹp"},
    {"name": "Tủ sách cộng đồng", "impact": "xây 50 thư viện mini cho xã vùng sâu", "role": "khách hàng quyên góp qua app"},
    {"name": "Sóng và máy tính cho em", "impact": "trao thiết bị học online cho học sinh khó khăn", "role": "Co-opBank đối ứng gấp đôi số tiền quyên góp"},
    {"name": "Sua nhà cho đoàn viên", "impact": "sửa chữa nhà cho cán bộ hợp tác xã khó khăn", "role": "trích phí phát hành thẻ Green"},
    {"name": "Nâng bước phụ nữ khởi nghiệp", "impact": "đào tạo tài chính cho 5.000 phụ nữ nông thôn", "role": "miễn phí tham gia khi mở tài khoản kinh doanh"},
    {"name": "ATM gạo nghĩa tình", "impact": "vận hành máy phát gạo mùa mưa bão", "role": "khách hàng đóng góp qua app Bambo"},
    {"name": "Cùng em đến trường vùng lũ", "impact": "tặng áo phao và dụng cụ học tập", "role": "tham gia bằng cách quyên góp ngay trên ứng dụng"},
]

for project in csr_initiatives:
    add_record(
        f"Chương trình {project['name']} mang lại điều gì?",
        f"{project['name']} {project['impact']} và lan tỏa giá trị bền vững cùng cộng đồng.",
    )
    add_record(
        f"Làm sao khách hàng tham gia {project['name']}?",
        f"Khách hàng có thể tham gia {project['name']} thông qua {project['role']} hoặc đăng ký làm tình nguyện viên tại chi nhánh.",
    )

if len(records) < 1000:
    filler_topics = [
        "dịch vụ cập nhật CCCD gắn chip",
        "hướng dẫn định danh eKYC",
        "quy trình xác thực khuôn mặt",
        "cách theo dõi hạn mức tín dụng",
        "hướng dẫn in biên lai điện tử",
        "đặt lịch tư vấn tài chính",
        "đề nghị cấp sổ séc doanh nghiệp",
        "kết nối máy POS không dây",
        "quản lý nhân sự trả lương",
        "kích hoạt thông báo số dư miễn phí",
    ]
    while len(records) < 1000:
        topic = random.choice(filler_topics)
        add_record(
            f"Tôi cần thông tin về {topic}",
            f"Quý khách có thể xem chi tiết {topic} trong mục Hỗ trợ trên ứng dụng hoặc liên hệ tổng đài 1900545554.",
        )

output_path = Path("embeddings/Question_coopBank_generated.xlsx")
df = pd.DataFrame(records[:1000])
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_excel(output_path, index=False)
print(f"Generated {len(df)} question-answer pairs at {output_path}")

