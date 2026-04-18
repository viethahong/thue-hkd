import json

with open('js/wiki-data.js', 'r') as f:
    content = f.read()

# Extract JSON
json_str = content[content.find('['):content.rfind(']')+1]
data = json.loads(json_str)

mapping = {
    "thuế_hộ_kinh_doa": {
        "title": "Cách tính thuế GTGT và TNCN cho 04 nhóm HKD năm 2026",
        "summary": "Tài liệu chi tiết phân loại 4 nhóm Hộ kinh doanh và phương pháp tính thuế tương ứng."
    },
    "hkd_có_doanh_thu_na": {
        "title": "Thông báo: HKD < 500tr tiếp tục dùng Hóa đơn điện tử",
        "summary": "Thông báo chính thức về việc các Hộ kinh doanh doanh thu dưới 500 triệu không bị ép buộc nâng cấp máy tính tiền mà vẫn được dùng HĐĐT."
    },
    "thông_tin_báo_chí": {
        "title": "Thông cáo Cục Thuế: HĐĐT cho HKD doanh thu < 500tr",
        "summary": "Nội dung trả lời báo chí của Cục Thuế nhằm trấn an người dân về quy định Hóa đơn điện tử mới."
    },
    "03_quy_định_mới_v": {
        "title": "03 quy định mới về hóa đơn đối với HKD từ 1/6/2025",
        "summary": "Tóm tắt 3 thay đổi quan trọng nhất về việc sử dụng hóa đơn chứng từ áp dụng giữa năm 2025."
    },
    "cách_tính_thuế_h": {
        "title": "Cách tính thuế HKD 2026: Nâng mức doanh thu miễn thuế",
        "summary": "Bài viết phân tích cụ thể tác động của việc nâng mức miễn thuế từ 100tr lên 500tr đối với Hộ kinh doanh nhỏ lẻ."
    },
    "chính_sách_thuế_": {
        "title": "Chính sách thuế mới cho hộ kinh doanh từ 2026",
        "summary": "Tổng hợp toàn bộ các chính sách, ưu đãi và thay đổi luật ảnh hưởng trực tiếp đến người kinh doanh."
    },
    "luật_thuế_thu_nh": {
        "title": "Luật Thuế Thu Nhập Cá Nhân 2025 (Số 109/2025/QH15)",
        "summary": "Toàn văn Luật Thuế TNCN sửa đổi, bổ sung quy định về biểu thuế, đối tượng nộp thuế và mức giảm trừ gia cảnh."
    },
    "nghị_quyết_68-nq_": {
        "title": "Nghị quyết 68-NQ/TW (Phát triển kinh tế tư nhân)",
        "summary": "Định hướng chiến lược của Trung ương về việc khuyến khích, tạo điều kiện cho kinh tế tư nhân phát triển mạnh mẽ."
    },
    "nghị_định_68_2026_": {
        "title": "Nghị định 68/2026/NĐ-CP (Chính sách thuế HKD mới)",
        "summary": "Văn bản dưới luật quy định chi tiết về cách tính thuế khoán, thuế kê khai cho cá nhân và Hộ kinh doanh."
    },
    "nghị_quyết_198_20": {
        "title": "Nghị quyết 198/2025/QH15 (Cơ chế phát triển KTTN)",
        "summary": "Nghị quyết đặc biệt của Quốc hội đề ra các chính sách ưu đãi đột phá hỗ trợ chuyển đổi số và phát triển doanh nghiệp."
    },
    "luật_quản_lý_thu": {
        "title": "Luật Quản lý thuế 2019 (Số 38/2019/QH14) - Bản 2025",
        "summary": "Các quy định về thời hạn kê khai, nộp thuế, xử phạt vi phạm hành chính trong lĩnh vực thuế."
    },
    "luật_thuế_giá_t": {
        "title": "Luật Thuế Giá Trị Gia Tăng 2024 (Số 48/2024/QH15)",
        "summary": "Luật Thuế GTGT mới nâng ngưỡng không chịu thuế lên 500 triệu đồng cho Hộ kinh doanh."
    },
    "nghị_định_123_2020": {
        "title": "Nghị định 123/2020/NĐ-CP (Hóa đơn, chứng từ)",
        "summary": "Nghị định nền tảng quy định về việc phát hành, quản lý và sử dụng hóa đơn điện tử hiện nay."
    }
}

for item in data:
    if item['id'] in mapping:
        item['title'] = mapping[item['id']]['title']
        item['summary'] = mapping[item['id']]['summary']

with open('js/wiki-data.js', 'w') as f:
    f.write(f"const WIKI_DATA = {json.dumps(data, ensure_ascii=False, indent=4)};\n")
