document.addEventListener('DOMContentLoaded', () => {
    const categorySelect = document.getElementById('category');
    const revenueInput = document.getElementById('revenue');
    const calculateBtn = document.getElementById('btn-calculate');
    const resultsArea = document.getElementById('results-area');
    const yearlyPreview = document.getElementById('yearly-preview');
    const revenueRadios = document.querySelectorAll('input[name="revenue-type"]');
    const hasExpensesCb = document.getElementById('has-expenses');
    const expenseInputWrap = document.getElementById('expense-input-wrap');
    const expenseInput = document.getElementById('expenses');

    // 1. Toggle Expense Input
    hasExpensesCb.addEventListener('change', () => {
        expenseInputWrap.style.display = hasExpensesCb.checked ? 'block' : 'none';
        if (!hasExpensesCb.checked) expenseInput.value = '';
    });

    // 2. Live Preview of Yearly Revenue
    const updateYearlyPreview = () => {
        const val = parseFloat(revenueInput.value) || 0;
        const type = document.querySelector('input[name="revenue-type"]:checked').value;
        const annual = type === 'monthly' ? val * 12 : val;
        yearlyPreview.textContent = formatVND(annual);
    };

    revenueInput.addEventListener('input', updateYearlyPreview);
    revenueRadios.forEach(r => r.addEventListener('change', updateYearlyPreview));

    // 2. Populate Categories
    TAX_DATA.categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat.id;
        option.textContent = cat.name;
        categorySelect.appendChild(option);
    });

    // 2. Handle Calculation
    calculateBtn.addEventListener('click', () => {
        const catId = categorySelect.value;
        const inputVal = parseFloat(revenueInput.value);
        const type = document.querySelector('input[name="revenue-type"]:checked').value;
        const annualRevenue = type === 'monthly' ? inputVal * 12 : inputVal;
        const annualExpenses = (hasExpensesCb.checked && expenseInput.value) ? parseFloat(expenseInput.value) : null;

        if (!catId) {
            alert('Vui lòng chọn ngành nghề kinh doanh');
            return;
        }
        if (isNaN(inputVal) || inputVal <= 0) {
            alert('Vui lòng nhập doanh thu lớn hơn 0');
            return;
        }

        // Show loading state
        const originalBtnText = calculateBtn.textContent;
        calculateBtn.disabled = true;
        calculateBtn.textContent = '⌛ Đang tính toán...';

        setTimeout(() => {
            const res = calculateTax(catId, annualRevenue, annualExpenses);
            displayResults(res);
            
            // Restore button
            calculateBtn.disabled = false;
            calculateBtn.textContent = originalBtnText;

            // Scroll to results on mobile
            resultsArea.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }, 500); // Small delay for UX feel
    });

    // 3. Display Logic
    function displayResults(res) {
        resultsArea.style.display = 'block';
        
        let html = '';

        if (res.isFree) {
            html = `
                <div class="result-card result-success">
                    <div class="result-title">🎉 Tin vui cho bạn!</div>
                    <p>Doanh thu của bạn từ 500 triệu/năm trở xuống thuộc diện <strong>MIỄN THUẾ</strong> (Không phải nộp thuế GTGT & TNCN).</p>
                    <div class="result-grid" style="margin-top: 15px;">
                        <div class="result-item">
                            <label>Trạng thái</label>
                            <span style="color: var(--success)">Không phải nộp thuế</span>
                        </div>
                        <div class="result-item">
                            <label>Hóa đơn điện tử</label>
                            <span>Chưa bắt buộc</span>
                        </div>
                    </div>
                    <p style="font-size: 0.875rem; color: var(--text-muted); margin-top: 10px;">
                        <em>* Bạn vẫn nên theo dõi sổ sách doanh thu để chứng minh khi cơ quan thuế yêu cầu.</em>
                    </p>
                </div>
            `;
        } else {
            html = `
                <div class="result-card result-tax">
                    <div class="result-title">📊 Kết quả ước tính</div>
                    
                    ${res.warning ? `<p style="color: var(--accent); font-weight: 600; margin-bottom: 15px; font-size: 0.9rem;">⚠️ ${res.warning}</p>` : ''}

                    <div class="result-grid">
                        <div class="result-item">
                            <label>Thuế GTGT (Vat)</label>
                            <span>${formatVND(res.vat)}</span>
                        </div>
                        <div class="result-item">
                            <label>Thuế TNCN</label>
                            <span>${formatVND(res.pit)}</span>
                        </div>
                        <div class="result-item">
                            <label>Tổng cộng phải nộp</label>
                            <span style="color: var(--primary)">${formatVND(res.total)}</span>
                        </div>
                    </div>

                    <div class="result-grid" style="border-top: 1px solid var(--border); padding-top: 15px;">
                        <div class="result-item">
                            <label>Kỳ kê khai</label>
                            <span>Mẫu tờ khai ${res.reportingCycle}</span>
                        </div>
                        <div class="result-item">
                            <label>Hình thức nộp</label>
                            <span>Ứng dụng eTax Mobile</span>
                        </div>
                        <div class="result-item">
                            <label>Hóa đơn điện tử</label>
                            <span style="color: ${res.einvoiceRequired ? 'var(--danger)' : 'var(--text-main)'}">
                                ${res.einvoiceRequired ? 'Bắt buộc dùng HĐĐT' : 'Không bắt buộc'}
                            </span>
                        </div>
                    </div>

                    <!-- PIT Method Comparison (Phase 3) -->
                    ${res.pit_method_b !== null ? `
                    <div style="background-color: #ecfdf5; border: 1px solid #d1fae5; padding: 16px; border-radius: 8px; margin-bottom: 20px;">
                        <label style="font-size: 0.75rem; color: #065f46; font-weight: 700; text-transform: uppercase;">So sánh 2 cách tính thuế TNCN</label>
                        <div style="display: flex; justify-content: space-between; margin-top: 8px; font-size: 0.9rem;">
                            <span>Cách 1 (Theo % doanh thu):</span>
                            <strong>${formatVND(res.pit_method_a)}</strong>
                        </div>
                        <div style="display: flex; justify-content: space-between; margin-top: 4px; font-size: 0.9rem;">
                            <span>Cách 2 (Theo lợi nhuận):</span>
                            <strong>${formatVND(res.pit_method_b)}</strong>
                        </div>
                        <p style="margin-top: 8px; font-weight: 600; color: #059669;">
                            💡 Chúng tôi gợi ý bạn dùng <strong>Cách ${res.suggested_method === 'a' ? '1' : '2'}</strong> để tiết kiệm ${formatVND(Math.abs(res.pit_method_a - res.pit_method_b))} (Giảm ~${Math.round(Math.abs(res.pit_method_a - res.pit_method_b) / Math.max(res.pit_method_a, 1) * 100)}%).
                        </p>
                    </div>
                    ` : ''}

                    <!-- Deadline Box -->
                    <div style="background-color: #fffbeb; border: 1px solid #fef3c7; padding: 16px; border-radius: 8px; margin-top: 15px;">
                        <label style="font-size: 0.75rem; color: #92400e; font-weight: 700; text-transform: uppercase;">Lưu ý về hạn nộp & Báo cáo</label>
                        <p style="font-size: 0.95rem; color: #92400e; margin-top: 4px;">${res.deadlines}</p>
                        <button onclick="downloadCalendar('${res.deadlines}', '${res.reportingCycle}')" style="margin-top: 10px; background: #92400e; color: white; border: none; padding: 6px 12px; border-radius: 4px; font-size: 0.8rem; cursor: pointer;">📅 Nhắc lịch nộp thuế (Add to Calendar)</button>
                    </div>

                    <p style="font-size: 0.875rem; color: var(--text-muted); margin-top: 15px;">
                        <strong>Cách tính:</strong> VAT tính trên tổng doanh thu. TNCN tính ${res.pit_method} (theo Luật 2025).
                    </p>
                </div>
            `;
        }

        resultsArea.innerHTML = html;
    }
});

// Global Calendar Exporter
window.downloadCalendar = (details, cycle) => {
    // Basic logic to determine date based on cycle
    let eventDate = '20260731'; // Default for Group 1/Quý 2
    if (cycle === 'Tháng') {
        eventDate = '20260220'; // Example for Group 4
    } else if (cycle === 'Quý') {
        eventDate = '20260430'; // Example for Quý 1
    }

    const calendarContent = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//ThueHKD//VN',
        'BEGIN:VEVENT',
        'SUMMARY:Lịch nhắc nộp báo cáo Thuế HKD 2026',
        'DESCRIPTION:' + details.replace(/,/g, '\\,'),
        'DTSTART:' + eventDate + 'T090000',
        'DTEND:' + eventDate + 'T100000',
        'RRULE:FREQ=YEARLY;COUNT=1',
        'END:VEVENT',
        'END:VCALENDAR'
    ].join('\r\n');

    const blob = new Blob([calendarContent], { type: 'text/calendar;charset=utf-8' });
    const link = document.createElement('a');
    link.href = window.URL.createObjectURL(blob);
    link.download = 'lich-thue-hkd-2026.ics';
    link.click();
};
