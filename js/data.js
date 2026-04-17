const TAX_DATA = {
    thresholds: {
        free: 500000000, // 500 million VND / year
        einvoice: 1000000000, // 1 billion VND / year
        method_change: 3000000000 // 3 billion VND / year
    },
    deadlines: {
        group1: { 
            title: 'Nộp thông báo doanh thu', 
            details: 'Riêng năm 2026: Nộp lần 1 trước 31/07/2026, lần 2 trước 31/01/2027.' 
        },
        group2_3: { 
            title: 'Khai nộp thuế theo Quý', 
            details: 'Trước ngày cuối cùng của tháng đầu tiên quý tiếp theo.' 
        },
        group4: { 
            title: 'Khai nộp thuế theo Tháng', 
            details: 'Trước ngày 20 của tháng tiếp theo.' 
        }
    },
    categories: [
        {
            id: 'trading',
            name: 'Phân phối, bán lẻ hàng hóa',
            description: 'Tạp hóa, quần áo, mỹ phẩm, đồ gia dụng...',
            vat_rate: 0.01,
            pit_rate: 0.005
        },
        {
            id: 'services_non_material',
            name: 'Ăn uống, cắt tóc, sửa chữa, dịch vụ (Không thầu nguyên vật liệu)',
            description: 'Quán cơm, cắt tóc, spa, sửa xe...',
            vat_rate: 0.05,
            pit_rate: 0.02
        },
        {
            id: 'manufacturing_transport',
            name: 'Sản xuất, vận tải, xây dựng (Có bao thầu nguyên vật liệu)',
            description: 'Xưởng gỗ, xe tải, thầu xây nhà...',
            vat_rate: 0.03,
            pit_rate: 0.015
        },
        {
            id: 'property_rental',
            name: 'Cho thuê nhà, mặt bằng, văn phòng',
            description: 'Cho thuê nhà ở, ki-ốt, kho bãi...',
            vat_rate: 0.05,
            pit_rate: 0.05,
            type: 'special_property'
        },
        {
            id: 'asset_rental_other',
            name: 'Cho thuê xe, máy móc, đại lý bảo hiểm/xổ số',
            description: 'Cho thuê xe ô tô, làm đại lý bán hàng...',
            vat_rate: 0.05,
            pit_rate: 0.05
        },
        {
            id: 'digital_content',
            name: 'Nội dung số, Livestream, Quảng cáo online',
            description: 'YouTuber, TikToker, chạy Ads, Game...',
            vat_rate: 0.05,
            pit_rate: 0.05
        },
        {
            id: 'others',
            name: 'Các hoạt động kinh doanh khác',
            description: 'Các ngành nghề không thuộc các nhóm trên',
            vat_rate: 0.02,
            pit_rate: 0.01
        }
    ]
};
