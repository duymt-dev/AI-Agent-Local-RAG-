import pandas as pd
from datetime import datetime, timedelta
import random
import os

def parse_qa_from_file(file_path):
    """
    Parse Q&A từ file Question_coopBank.txt
    Trả về list các tuple (question, answer)
    """
    qa_pairs = []
    current_question = None
    current_answer = None
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            
            # Bỏ qua dòng trống
            if not line:
                # Nếu đã có cả Q và A, lưu vào list
                if current_question and current_answer:
                    qa_pairs.append((current_question, current_answer))
                    current_question = None
                    current_answer = None
                continue
            
            # Parse câu hỏi (Q :)
            if line.startswith('Q :'):
                # Nếu đã có Q và A trước đó, lưu vào list
                if current_question and current_answer:
                    qa_pairs.append((current_question, current_answer))
                current_question = line[3:].strip()  # Bỏ "Q :"
                current_answer = None
            
            # Parse câu trả lời (A :)
            elif line.startswith('A :'):
                current_answer = line[3:].strip()  # Bỏ "A :"
        
        # Lưu cặp cuối cùng nếu có
        if current_question and current_answer:
            qa_pairs.append((current_question, current_answer))
    
    except Exception as e:
        print(f"⚠️ Lỗi khi đọc file Q&A: {e}")
        return []
    
    return qa_pairs


def create_all_seed_data():
    """
    Tạo tất cả dữ liệu (30 bản ghi) một lần với logic ngày tháng:
    - 10 bản ghi đầu: cùng 1 ngày (daily)
    - 10 bản ghi tiếp theo: các ngày trong tuần (weekly, bao gồm daily)
    - 10 bản ghi cuối: các ngày trong tháng (monthly, bao gồm weekly)
    Trả về: (lich_hen_data, danh_gia_data, lich_su_tro_chuyen_data)
    """
    # 1. Transaction Points - Dùng cho JOIN
    transaction_points = [
        ("Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Tây", "Thửa số 9, ô số 3, Khu hành chính mới, Phường Hà Đông, thành phố Hà Nội", "024.33554771"),
        ("Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Nội", "Tòa nhà M2, Lô số 2 Đường Võ Chí Công, Phường Tây Hồ, thành phố Hà Nội", "024.33113888"),
        ("Phòng giao dịch Hoàng Đạo Thúy - Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Sở giao dịch", "Tầng 4 tòa nhà N04 đường Hoàng Đạo Thúy, phường Yên Hòa, thành phố Hà Nội", "024.32089938"),
        ("Phòng giao dịch số 1 - Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Nội", "Số 177 Tôn Đức Thắng, Phường Văn Miếu- Quốc Tử Giám, thành phố Hà Nội", "024.39748646"),
        ("Phòng giao dịch số 1 - Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Tây", "Số 31, Nguyễn Thái Học, Phường Hà Đông, thành phố Hà Nội", "024.33554784"),
        ("Phòng giao dịch số 2 - Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Tây", "Số 119 đường Tây mỗ, Phường Tây Mỗ, thành phố Hà Nội", "024.37893077"),
        ("Phòng giao dịch số 3 - Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Tây", "Số 145, Tây Sơn, Xã Đan Phượng, thành phố Hà Nội", "024.33529599"),
        ("Phòng giao dịch số 5 - Ngân hàng Hợp tác xã Việt Nam - Chi nhánh Hà Nội", "Số 110 Hồng Tiến, Phường Bồ Đề, thành phố Hà Nội", "024.39260578"),
        ("Sở giao dịch", "Tòa nhà 15T đường Nguyễn Thị Định, phường Yên Hòa, thành phố Hà Nội", "024.39741612"),
        ("Phòng giao dịch Cầu Giấy", "Số 123 Trần Duy Hưng, Phường Trung Hòa, thành phố Hà Nội", "024.37891234"),
    ]
    
    # 2. Tạo dữ liệu Schedules và Customers (JOIN với transaction_points)
    first_names = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Hồ"]
    last_names = ["Văn", "Thị", "Đức", "Minh", "Hương", "Lan", "Anh", "Hùng", "Dũng", "Thảo"]
    middle_names = ["Thị", "Văn", "Đức", "Minh", "Hồng", "Thanh", "Quang", "Đình", "Xuân", "Thu"]
    
    # Lấy ngày hiện tại, đặt về đầu tháng để dễ tính toán
    base_date = datetime.now().replace(day=1, hour=8, minute=0, second=0, microsecond=0)
    
    # Tạo 30 bản ghi Lịch hẹn với logic ngày tháng:
    # - 10 bản ghi đầu (0-9): cùng 1 ngày (ngày 1, chỉ khác giờ) - DAILY
    # - 10 bản ghi tiếp theo (10-19): các ngày trong tuần (ngày 2-7) - WEEKLY
    # - 10 bản ghi cuối (20-29): các ngày trong tháng (tuần 2-4) - MONTHLY
    lich_hen_data = []
    for i in range(30):
        if i < 10:
            # Daily: 10 bản ghi cùng ngày (ngày 1), chỉ khác giờ
            appointment_date = base_date + timedelta(hours=random.randint(8, 17))
        elif i < 20:
            # Weekly: 10 bản ghi trong tuần (ngày 2-7)
            day_offset = 1 + ((i - 10) % 6)  # Ngày 2-7
            appointment_date = base_date + timedelta(days=day_offset, hours=random.randint(8, 17))
        else:
            # Monthly: 10 bản ghi trong tháng (tuần 2-4, tức ngày 8-30)
            day_offset = 8 + ((i - 20) % 23)  # Ngày 8-30
            appointment_date = base_date + timedelta(days=day_offset, hours=random.randint(8, 17))
        
        other_info = f"Ghi chú lịch hẹn số {i+1}"
        transaction_point_idx = i % len(transaction_points)
        tp = transaction_points[transaction_point_idx]
        
        # Tạo thông tin customer
        customer_name = f"{random.choice(first_names)} {random.choice(middle_names)} {random.choice(last_names)}"
        customer_phone = f"09{random.randint(10000000, 99999999)}"
        
        # Tạo dòng dữ liệu JOIN (giống VIEW vw_lich_hen)
        lich_hen_data.append([
            appointment_date.strftime('%Y-%m-%d %H:%M:%S'),  # Ngày giờ hẹn
            customer_name,  # Tên khách hàng
            customer_phone,  # Số điện thoại
            tp[0],  # Điểm giao dịch (point_name)
            tp[1],  # Địa chỉ điểm giao dịch
            tp[2],  # Số điện thoại điểm giao dịch
            other_info  # Ghi chú
        ])
    
    # Tạo 30 bản ghi Đánh giá dịch vụ
    comments = [
        "Dịch vụ tốt, nhân viên nhiệt tình",
        "Rất hài lòng với chất lượng phục vụ",
        "Cần cải thiện thời gian chờ đợi",
        "Phục vụ chuyên nghiệp, đúng hẹn",
        "Không gian đẹp, thoải mái",
        "Nhân viên tư vấn rõ ràng, dễ hiểu",
        "Thủ tục nhanh gọn",
        "Cần mở rộng thêm dịch vụ",
        "Hài lòng với chất lượng",
        "Tốt, sẽ quay lại",
        "Dịch vụ xuất sắc, rất hài lòng",
        "Nhân viên thân thiện, chuyên nghiệp",
        "Thời gian chờ đợi hợp lý",
        "Cơ sở vật chất hiện đại",
        "Hỗ trợ khách hàng tốt",
        "Giao dịch nhanh chóng",
        "Thông tin rõ ràng, dễ hiểu",
        "Đáng tin cậy",
        "Chất lượng phục vụ cao",
        "Sẽ giới thiệu cho bạn bè",
        "Rất ấn tượng với dịch vụ",
        "Nhân viên tận tâm",
        "Quy trình đơn giản",
        "Hài lòng với trải nghiệm",
        "Dịch vụ vượt mong đợi",
        "Chuyên nghiệp và hiệu quả",
        "Rất tốt, không có gì phàn nàn",
        "Đáng giá với chi phí",
        "Sẽ quay lại sử dụng",
        "Tuyệt vời!"
    ]
    
    danh_gia_data = []
    for i in range(30):
        # Lấy thông tin từ lich_hen_data để đảm bảo tính nhất quán
        customer_name = lich_hen_data[i][1]  # Tên khách hàng
        phone = lich_hen_data[i][2]  # Số điện thoại
        rating_features = random.randint(3, 5)
        rating_answer = random.randint(3, 5)
        rating_response = random.randint(3, 5)
        comment = comments[i]
        
        danh_gia_data.append([
            customer_name,  # Tên khách hàng
            phone,  # Số điện thoại
            rating_features,  # Đánh giá tính năng AI
            rating_answer,    # Đánh giá câu trả lời AI
            rating_response,  # Đánh giá thời gian phản hồi AI
            comment  # Nhận xét
        ])
    
    # Tạo 30 bản ghi Lịch sử trò chuyện - Lấy từ file Question_coopBank.txt
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    qa_file_path = os.path.join(project_root, 'embeddings', 'Question_coopBank.txt')
    
    qa_pairs = parse_qa_from_file(qa_file_path)
    
    if not qa_pairs:
        print(f"⚠️ Không tìm thấy Q&A từ file: {qa_file_path}")
        qa_pairs = [
            ("Câu hỏi mẫu", "Câu trả lời mẫu")
        ]
    
    lich_su_tro_chuyen_data = []
    for i in range(30):
        qa_idx = i % len(qa_pairs)
        question, answer = qa_pairs[qa_idx]
        lich_su_tro_chuyen_data.append([
            question,  # Câu hỏi
            answer     # Câu trả lời
        ])
    
    return lich_hen_data, danh_gia_data, lich_su_tro_chuyen_data


def create_seed_excel(num_records, lich_hen_data, danh_gia_data, lich_su_tro_chuyen_data):
    """
    Tạo file Excel seed với số lượng bản ghi chỉ định từ dữ liệu đã tạo sẵn
    
    Args:
        num_records: Số lượng bản ghi (10, 20, hoặc 30)
        lich_hen_data: List tất cả 30 bản ghi lịch hẹn
        danh_gia_data: List tất cả 30 bản ghi đánh giá
        lich_su_tro_chuyen_data: List tất cả 30 bản ghi lịch sử trò chuyện
    """
    # Lấy num_records bản ghi đầu tiên (đảm bảo tính kế thừa)
    lich_hen_subset = lich_hen_data[:num_records]
    danh_gia_subset = danh_gia_data[:num_records]
    lich_su_tro_chuyen_subset = lich_su_tro_chuyen_data[:num_records]
    
    # Tạo DataFrame
    df_lich_hen = pd.DataFrame(lich_hen_subset, columns=[
        'Ngày giờ hẹn',
        'Tên khách hàng',
        'Số điện thoại',
        'Email',
        'Điểm giao dịch',
        'Địa chỉ điểm giao dịch',
        'Số điện thoại điểm giao dịch',
        'Ghi chú',
        'Trạng thái'
    ])
    
    df_danh_gia = pd.DataFrame(danh_gia_subset, columns=[
        'Tên khách hàng',
        'Số điện thoại',
        'ĐG Tính năng AI',
        'ĐG Câu trả lời AI',
        'ĐG Thời gian phản hồi AI',
        'Nhận xét'
    ])
    
    df_lich_su_tro_chuyen = pd.DataFrame(lich_su_tro_chuyen_subset, columns=[
        'Câu hỏi',
        'Câu trả lời'
    ])
    
    # Tạo file Excel
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    os.makedirs(data_dir, exist_ok=True)
    output_file = os.path.join(data_dir, f'seed_data_{num_records}.xlsx')
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df_lich_hen.to_excel(writer, sheet_name='Lịch hẹn', index=False)
        df_danh_gia.to_excel(writer, sheet_name='Đánh giá dịch vụ', index=False)
        # Bỏ sheet "Điểm giao dịch" vì đã JOIN trong "Lịch hẹn"
        df_lich_su_tro_chuyen.to_excel(writer, sheet_name='Lịch sử trò chuyện', index=False)
    
    print(f"[OK] Da tao file seed Excel: {output_file}")
    print(f"   - Lich hen: {len(df_lich_hen)} ban ghi")
    print(f"   - Danh gia dich vu: {len(df_danh_gia)} ban ghi")
    print(f"   - Lich su tro chuyen: {len(df_lich_su_tro_chuyen)} ban ghi")
    
    return output_file


def create_all_seed_files():
    """
    Tạo 3 file Excel với số lượng bản ghi tăng dần:
    - 10 bản ghi: demo cho daily export (tất cả trong 1 ngày)
    - 20 bản ghi: demo cho weekly export (tất cả trong 1 tuần, bao gồm ngày của daily)
    - 30 bản ghi: demo cho monthly export (tất cả trong 1 tháng, bao gồm tuần của weekly)
    """
    print("="*60)
    print("🚀 BẮT ĐẦU TẠO FILE SEED EXCEL")
    print("="*60)
    
    # Tạo tất cả dữ liệu một lần (30 bản ghi)
    print("\n📊 Đang tạo dữ liệu mẫu (30 bản ghi)...")
    print("   - 10 bản ghi đầu: cùng 1 ngày (daily)")
    print("   - 10 bản ghi tiếp: các ngày trong tuần (weekly)")
    print("   - 10 bản ghi cuối: các ngày trong tháng (monthly)")
    lich_hen_data, danh_gia_data, lich_su_tro_chuyen_data = create_all_seed_data()
    
    # Tạo 3 file với số lượng bản ghi tăng dần
    for num_records in [10, 20, 30]:
        print(f"\n📄 Đang tạo file với {num_records} bản ghi...")
        create_seed_excel(num_records, lich_hen_data, danh_gia_data, lich_su_tro_chuyen_data)
    
    print("\n" + "="*60)
    print("✅ HOÀN TẤT TẠO FILE SEED EXCEL")
    print("="*60)
    print("📁 Đã tạo 3 file với tính kế thừa:")
    print("   - seed_data_10.xlsx (10 bản ghi - demo daily, cùng 1 ngày)")
    print("   - seed_data_20.xlsx (20 bản ghi - demo weekly, cùng 1 tuần, bao gồm daily)")
    print("   - seed_data_30.xlsx (30 bản ghi - demo monthly, cùng 1 tháng, bao gồm weekly)")
    print("="*60)


if __name__ == "__main__":
    create_all_seed_files()
