import json

existing_data = [
    {
        "id": "tax-rates",
        "category": "general",
        "title": "Luật Thuế & Thuế Suất 2026",
        "icon": "📊",
        "keywords": ["500 triệu", "thuế suất", "tncn", "vat", "doanh thu", "tổng thu nhập", "miễn thuế"],
        "summary": "Đây là phần quan trọng nhất: Từ 2026, ngưỡng doanh thu tính thuế đã được nâng từ 100tr lên 500tr/năm. Nếu bạn bán dưới mức này, bạn hoàn toàn miễn thuế VAT và TNCN. Nếu trên mức này, bạn có 2 cách tính thuế TNCN tùy vào sổ sách chứng từ của mình.",
        "content": [
            {
                "type": "quote",
                "text": "Hộ kinh doanh, cá nhân kinh doanh có hoạt động sản xuất, kinh doanh có mức doanh thu năm từ 500 triệu đồng trở xuống thuộc đối tượng không chịu thuế giá trị gia tăng. (Khoản 1, Điều 3, Nghị định 68/2026/NĐ-CP)",
                "source": "Nghị định 68/2026/NĐ-CP"
            },
            {
                "type": "quote",
                "text": "Cá nhân kinh doanh có doanh thu năm trên 500 triệu đồng đến 03 tỷ đồng: thuế suất TNCN 15% tính trên thu nhập. (Điều 7, Luật Thuế TNCN 2025)",
                "source": "Luật Thuế TNCN 2025"
            }
        ],
        "documents": [
            { "name": "Luật Thuế GTGT 2024", "path": "references/van-ban-phap-luat/Luật_thuế_giá_trị_gia_tăng_năm_2024_số_48_2024_QH15_áp_dụng_2025_mới_nhất.md" },
            { "name": "Luật Thuế TNCN 2025", "path": "references/van-ban-phap-luat/Luật_Thuế_thu_nhập_cá_nhân_2025_số_109_2025_QH15_-_Toàn_văn_mới_nhất_mới_nhất.md" },
            { "name": "Nghị định 68/2026/NĐ-CP", "path": "references/van-ban-phap-luat/Nghị_định_68_2026_NĐ-CP_chính_sách_thuế_và_quản_lý_thuế_đối_với_hộ_kinh_doanh_cá_nhân_kinh_doanh_mới.md" }
        ],
        "relatedIds": ["incentives", "tax-management"]
    },
    {
        "id": "e-invoice",
        "category": "general",
        "title": "Hóa Đơn Điện Tử (HĐĐT)",
        "icon": "🧾",
        "keywords": ["hóa đơn", "điện tử", "mã cơ quan thuế", "máy tính tiền", "1 tỷ", "500 triệu", "hđđt"],
        "summary": "Từ tháng 6/2025, tất cả HKD có doanh thu từ 1 tỷ/năm bắt buộc phải dùng HĐĐT có mã từ máy tính tiền. Riêng anh em có doanh thu dưới 500tr thì 'thở phào' vì được tiếp tục dùng hóa đơn cũ hoặc không bắt buộc dùng HĐĐT theo thông tin mới nhất từ Cục Thuế.",
        "content": [
            {
                "type": "quote",
                "text": "Hộ kinh doanh, cá nhân kinh doanh có doanh thu tính thuế GTGT hằng năm từ 01 tỷ đồng trở lên thì phải áp dụng hóa đơn điện tử có mã của cơ quan thuế, hóa đơn điện tử khởi tạo từ máy tính tiền. (Khoản 5, Điều 8, Nghị định 68/2026/NĐ-CP)",
                "source": "Nghị định 68/2026/NĐ-CP"
            }
        ],
        "documents": [
            { "name": "Nghị định 123/2020/NĐ-CP", "path": "references/van-ban-phap-luat/Nghị_định_123_2020_NĐ-CP_quy_định_hóa_đơn_chứng_từ_mới_nhất.md" },
            { "name": "Thông tin Cục Thuế về HĐĐT", "path": "references/HKD_có_doanh_thu_năm_dưới_500_triệu_được_tiếp_tục_sử_dụng_hóa_đơn_điện_tử_theo_thông_tin_mới_nhất_từ.md" }
        ],
        "relatedIds": ["tax-management"]
    },
    {
        "id": "tax-management",
        "category": "general",
        "title": "Quản Lý Thuế & Kê Khai",
        "icon": "📝",
        "keywords": ["kê khai", "etax mobile", "quyết toán", "thời hạn", "deadline", "quý", "tháng", "tờ khai"],
        "summary": "Thời của 'thuế khoán' (ấn định số tiền) đang dần khép lại. Nhà nước khuyến khích chúng ta tự kê khai qua app eTax Mobile. Nếu bạn doanh thu trên 500tr, bạn sẽ phải nộp tờ khai theo Quý. Deadline nộp quý là ngày cuối cùng của tháng đầu tiên quý tiếp theo.",
        "content": [
            {
                "type": "quote",
                "text": "Trường hợp khai thuế theo quý thì thời hạn nộp hồ sơ khai thuế chậm nhất là ngày cuối cùng của tháng đầu tiên của quý tiếp theo. (Điểm a, Khoản 3, Điều 8, Nghị định 68/2026/NĐ-CP)",
                "source": "Nghị định 68/2026/NĐ-CP"
            }
        ],
        "documents": [
            { "name": "Nghị định 68/2026/NĐ-CP", "path": "references/van-ban-phap-luat/Nghị_định_68_2026_NĐ-CP_chính_sách_thuế_và_quản_lý_thuế_đối_với_hộ_kinh_doanh_cá_nhân_kinh_doanh_mới.md" },
            { "name": "Luật Quản lý thuế 2019", "path": "references/van-ban-phap-luat/Luật_quản_lý_thuế_2019_số_38_2019_QH14_áp_dụng_năm_2025_mới_nhất.md" }
        ],
        "relatedIds": ["tax-rates", "e-invoice"]
    },
    {
        "id": "incentives",
        "category": "general",
        "title": "Chính Sách Ưu Đãi",
        "icon": "🎁",
        "keywords": ["ưu đãi", "miễn giảm", "công nghệ số", "startup", "chuyển đổi số", "hỗ trợ"],
        "summary": "Chính phủ đang có nhiều cơ chế đặc biệt để hỗ trợ kinh tế tư nhân. Đặc biệt là các chính sách miễn giảm thuế cho HKD chuyển đổi lên Doanh nghiệp hoặc các dự án công nghệ số, đổi mới sáng tạo.",
        "content": [
            {
                "type": "quote",
                "text": "Miễn thuế thu nhập cá nhân trong thời hạn 05 năm đối với thu nhập từ tiền lương, tiền công của cá nhân là nhân lực công nghiệp công nghệ số chất lượng cao. (Khoản 2, Điều 5, Luật Thuế TNCN 2025)",
                "source": "Luật Thuế TNCN 2025"
            }
        ],
        "documents": [
            { "name": "Nghị quyết 198/2025/QH15", "path": "references/van-ban-phap-luat/Nghị_quyết_198_2025_QH15_cơ_chế_chính_sách_đặc_biệt_phát_triển_kinh_tế_tư_nhân.md" },
            { "name": "Nghị quyết 68-NQ/TW", "path": "references/van-ban-phap-luat/Nghị_quyết_68-NQ_TW_2025_phát_triển_kinh_tế_tư_nhân.md" }
        ],
        "relatedIds": ["tax-rates"]
    },
    {
        "id": "ai-assistant",
        "category": "ai",
        "title": "Hỏi đáp với AI",
        "icon": "🤖",
        "keywords": ["chatbot", "hỏi đáp", "trợ lý", "ai", "tư vấn"],
        "summary": "Đây là trợ lý ảo chuyên sâu về Thuế HKD 2026. Bạn có thể hỏi bất cứ vấn đề gì, AI sẽ tự động tra cứu các văn bản luật trong thư viện để trả lời bạn ngay lập tức.",
        "content": [],
        "documents": [],
        "relatedIds": ["tax-rates", "e-invoice", "tax-management"]
    }
]

import os

def process_file(filepath, category, default_icon):
    filename = os.path.basename(filepath)
    title = filename.replace('.md', '').replace('_', ' ')
    if len(title) > 60:
        title = title[:57] + '...'
    
    return {
        "id": filename.split('.')[0].lower()[:20],
        "category": category,
        "title": title,
        "icon": default_icon,
        "keywords": [word.lower() for word in title.split(' ') if len(word) > 3][:5],
        "summary": f"Tài liệu toàn văn: {title}",
        "content": [],
        "documents": [
            { "name": title, "path": filepath }
        ],
        "relatedIds": []
    }

references_dir = "references"
van_ban_dir = "references/van-ban-phap-luat"

for f in os.listdir(references_dir):
    if f.endswith('.md'):
        existing_data.append(process_file(f"{references_dir}/{f}", "reference", "📚"))

for f in os.listdir(van_ban_dir):
    if f.endswith('.md'):
        existing_data.append(process_file(f"{van_ban_dir}/{f}", "law", "⚖️"))

with open('js/wiki-data.js', 'w') as f:
    f.write(f"const WIKI_DATA = {json.dumps(existing_data, ensure_ascii=False, indent=4)};\n")
