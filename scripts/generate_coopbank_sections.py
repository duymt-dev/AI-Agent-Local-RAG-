import random
from pathlib import Path


OUTPUT_FILE = Path("embeddings/source_documents/coopbank-general-extended.txt")
TOTAL_SECTIONS = 1000


regions = [
    "Đồng bằng sông Hồng",
    "Trung du miền núi phía Bắc",
    "Bắc Trung Bộ",
    "Duyên hải Nam Trung Bộ",
    "Tây Nguyên",
    "Đông Nam Bộ",
    "Đồng bằng sông Cửu Long",
    "Thủ đô Hà Nội",
    "Thành phố Hồ Chí Minh",
    "Vùng kinh tế trọng điểm miền Trung",
]

segments = [
    "khách hàng cá nhân",
    "khách hàng doanh nghiệp",
    "hợp tác xã nông nghiệp",
    "tổ chức phi lợi nhuận",
    "khách hàng ưu tiên",
    "doanh nghiệp xuất khẩu",
    "chuỗi bán lẻ",
    "cơ quan hành chính sự nghiệp",
    "quỹ tín dụng nhân dân",
    "cộng đồng khởi nghiệp",
]

channels = [
    "Co-opBank Mobile Banking",
    "CF-eBank",
    "Business One",
    "kiosk Bambo",
    "quầy giao dịch thông minh",
    "tổng đài 1900545554",
    "cổng API doanh nghiệp",
    "ứng dụng chấm công liên kết",
    "mạng lưới ATM Co-opBank",
    "chi nhánh số hóa",
]

initiatives = [
    "chuyển đổi số toàn diện",
    "kết nối chuỗi cung ứng",
    "tài trợ thương mại xanh",
    "hỗ trợ nông nghiệp thông minh",
    "mở rộng mạng lưới đại lý",
    "phát triển sản phẩm thẻ",
    "nâng cấp hạ tầng thanh toán",
    "đào tạo kỹ năng tài chính",
    "chương trình ESG Co-opFuture",
    "trung tâm dữ liệu dự phòng",
]

metrics = [
    "tăng trưởng dư nợ 12%/năm",
    "tỷ lệ CASA vượt 25%",
    "thời gian phê duyệt vay giảm còn 24 giờ",
    "mạng lưới đối tác lên 1.500 đơn vị",
    "mức độ hài lòng đạt 4,8/5",
    "tỷ lệ giao dịch số chiếm 92%",
    "số hóa 100% quy trình tín dụng bán lẻ",
    "giảm 18% chi phí vận hành",
    "tăng 30% lượng người dùng ứng dụng",
    "lợi nhuận trước thuế tăng 15%",
]

partnerships = [
    "tập đoàn công nghệ trong nước",
    "tổ chức tài chính vi mô",
    "đối tác viễn thông",
    "hệ sinh thái thương mại điện tử",
    "chuỗi siêu thị hợp tác xã",
    "đơn vị fintech",
    "doanh nghiệp năng lượng tái tạo",
    "tổ chức giáo dục đại học",
    "cảng biển và logistics",
    "các hiệp hội ngành nghề",
]

csr_projects = [
    "Chung tay vì vùng cao",
    "ATM gạo nghĩa tình",
    "Học bổng Co-opBank Future",
    "Trồng cây phủ xanh đồi trọc",
    "Khởi nghiệp nông nghiệp sạch",
    "Nâng bước phụ nữ hợp tác xã",
    "Tủ sách cộng đồng",
    "Cầu nông thôn mới",
    "Lớp học số lưu động",
    "Hỗ trợ y tế tuyến cơ sở",
]

def make_section(section_id: int) -> str:
    region = random.choice(regions)
    segment = random.choice(segments)
    channel = random.choice(channels)
    initiative = random.choice(initiatives)
    metric = random.choice(metrics)
    partner = random.choice(partnerships)
    csr = random.choice(csr_projects)

    title = f"Section {section_id + 1:04d} - {initiative.capitalize()} tại {region}"
    paragraph_1 = (
        f"Co-opBank đẩy mạnh {initiative} ở {region} nhằm phục vụ {segment}. "
        f"Mô hình quản trị linh hoạt giúp ngân hàng giữ vững vai trò trụ cột cho hệ thống QTDND."
    )
    paragraph_2 = (
        f"Các giao dịch được số hóa thông qua kênh {channel}, đảm bảo {metric}. "
        f"Hợp tác với {partner} giúp sản phẩm phù hợp thực tế địa phương."
    )
    paragraph_3 = (
        f"Bên cạnh hoạt động kinh doanh, chương trình CSR {csr} được triển khai song hành, "
        f"góp phần lan tỏa giá trị cộng đồng và nâng cao hình ảnh thương hiệu."
    )

    return f"# {title}\n\n{paragraph_1}\n\n{paragraph_2}\n\n{paragraph_3}\n\n---\n"


def generate_sections():
    random.seed(42)
    sections = [make_section(i) for i in range(TOTAL_SECTIONS)]
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text("".join(sections), encoding="utf-8")
    print(f"Wrote {TOTAL_SECTIONS} sections to {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_sections()

