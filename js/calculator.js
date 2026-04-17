/**
 * Tax Calculation Logic for HKD 2026 - Optimized Phase 2 & 3
 */

const calculateTax = (categoryId, annualRevenue, annualExpenses = null) => {
    const category = TAX_DATA.categories.find(c => c.id === categoryId);
    if (!category || isNaN(annualRevenue)) return null;

    const results = {
        isFree: annualRevenue <= TAX_DATA.thresholds.free,
        vat: 0,
        pit: 0,
        pit_method_a: 0, // % on revenue
        pit_method_b: null, // % on profit
        suggested_method: 'a',
        total: 0,
        einvoiceRequired: annualRevenue >= TAX_DATA.thresholds.einvoice,
        reportingCycle: annualRevenue > 50000000000 ? 'Tháng' : 'Quý',
        deadlines: '',
        warning: ''
    };

    if (results.isFree) {
        results.deadlines = TAX_DATA.deadlines.group1.details;
        return results;
    }

    // 1. Calculate VAT: Total Revenue * Category Rate
    results.vat = annualRevenue * category.vat_rate;

    // 2. Calculate PIT Method A: (Revenue - 500M) * Category Rate
    const excessRevenue = annualRevenue - TAX_DATA.thresholds.free;
    results.pit_method_a = excessRevenue * category.pit_rate;

    // 3. Calculate PIT Method B (Profit-based) if expenses provided
    if (annualExpenses !== null) {
        const profit = Math.max(0, annualRevenue - annualExpenses);
        let rate = 0.15; // Default Nhóm 2
        if (annualRevenue > 50000000000) rate = 0.20; // Nhóm 4
        else if (annualRevenue > 3000000000) rate = 0.17; // Nhóm 3
        
        results.pit_method_b = profit * rate;
        
        // Suggest the cheaper one
        if (results.pit_method_b < results.pit_method_a) {
            results.suggested_method = 'b';
            results.pit = results.pit_method_b;
            results.pit_method = `Lợi nhuận (${(rate*100).toFixed(0)}% trên lãi)`;
        } else {
            results.suggested_method = 'a';
            results.pit = results.pit_method_a;
            results.pit_method = `${(category.pit_rate*100).toFixed(1)}% Doanh thu vượt 500tr`;
        }
    } else {
        results.pit = results.pit_method_a;
        results.pit_method = `${(category.pit_rate*100).toFixed(1)}% Doanh thu vượt 500tr`;
    }

    // 4. Determine Deadlines & Warnings
    if (annualRevenue <= TAX_DATA.thresholds.method_change) {
        results.deadlines = TAX_DATA.deadlines.group2_3.details;
    } else {
        const isGroup4 = annualRevenue > 50000000000;
        results.deadlines = isGroup4 ? TAX_DATA.deadlines.group4.details : TAX_DATA.deadlines.group2_3.details;
        
        if (annualExpenses === null) {
            results.warning = `Doanh thu trên 3 tỷ bắt buộc tính thuế theo Lợi nhuận. Bạn cần theo dõi chi phí để tính chính xác.`;
        }
    }

    results.total = results.vat + results.pit;
    return results;
};

const formatVND = (amount) => {
    return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(amount);
};
