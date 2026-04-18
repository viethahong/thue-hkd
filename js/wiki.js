document.addEventListener('DOMContentLoaded', () => {
    const topicList = document.getElementById('topicList');
    const wikiMainContent = document.getElementById('wikiMainContent');
    const docModal = document.getElementById('docModal');
    const modalTitle = document.getElementById('modalTitle');
    const modalBody = document.getElementById('modalBody');
    const searchInput = document.getElementById('searchInput');

    let currentSelectedId = null;

    // Handle URL search parameters on load
    const urlParams = new URLSearchParams(window.location.search);
    const searchQuery = urlParams.get('search');
    if (searchQuery) {
        setTimeout(() => {
            searchInput.value = searchQuery;
            searchInput.dispatchEvent(new Event('input'));
        }, 100);
    }

    // Render Sidebar Topics
    function renderSidebar(filteredData = WIKI_DATA) {
        if (filteredData.length === 0) {
            topicList.innerHTML = '<li style="padding: 12px; color: var(--text-muted); font-size: 0.9rem;">Không tìm thấy kết quả...</li>';
            return;
        }

        // Determine which category should be open based on selection
        const selectedTopic = currentSelectedId ? WIKI_DATA.find(t => t.id === currentSelectedId) : null;
        const activeCategory = selectedTopic ? selectedTopic.category : 'general';

        const categories = {
            'general': { title: '📌 Thông tin tổng hợp', items: [], isOpen: activeCategory === 'general' },
            'reference': { title: '📚 Tài liệu tham khảo', items: [], isOpen: activeCategory === 'reference' },
            'law': { title: '⚖️ Văn bản pháp lý', items: [], isOpen: activeCategory === 'law' },
            'ai': { title: null, items: [], isSpecial: true }
        };

        filteredData.forEach(topic => {
            const cat = topic.category || 'general';
            if (categories[cat]) {
                categories[cat].items.push(topic);
            }
        });

        let html = '';
        for (const [key, cat] of Object.entries(categories)) {
            if (cat.items.length > 0) {
                if (cat.title) {
                    html += `<div class="sidebar-title ${cat.isOpen ? 'open' : ''}" onclick="toggleAccordion(this)">
                                <span>${cat.title}</span>
                                <span class="chevron">▼</span>
                             </div>`;
                    html += `<div class="accordion-content ${cat.isOpen ? 'open' : ''}">`;
                }
                
                html += cat.items.map(topic => `
                    <li class="topic-item ${topic.id === currentSelectedId ? 'active' : ''}" data-id="${topic.id}">
                        <span style="min-width: 20px;">${topic.icon}</span>
                        <span style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${topic.title}">${topic.title}</span>
                    </li>
                `).join('');

                if (cat.title) {
                    html += `</div>`;
                }
            }
        }

        topicList.innerHTML = html;

        // Event Listeners for topics
        document.querySelectorAll('.topic-item').forEach(item => {
            item.addEventListener('click', () => {
                const id = item.dataset.id;
                selectTopic(id);
            });
        });
    }

    // Helper for manual toggle (prevents re-render if just opening)
    window.toggleAccordion = (el) => {
        el.classList.toggle('open');
        el.nextElementSibling.classList.toggle('open');
    };

    // Select and Scroll to Topic
    window.selectTopic = (id) => {
        currentSelectedId = id;
        renderSidebar(); // Update active state
        renderContent(id);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    };

    // Smart Search Logic
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase().trim();
        if (!query) {
            renderSidebar(WIKI_DATA);
            return;
        }

        const filtered = WIKI_DATA.filter(topic => {
            const inTitle = topic.title.toLowerCase().includes(query);
            const inSummary = topic.summary.toLowerCase().includes(query);
            const inKeywords = topic.keywords.some(kw => kw.toLowerCase().includes(query));
            return inTitle || inSummary || inKeywords;
        });

        renderSidebar(filtered);
    });

    // Render Main Content Area
    function renderContent(topicId) {
        const topic = WIKI_DATA.find(t => t.id === topicId);
        if (!topic) return;

        let contentHtml = `
            <div class="wiki-header">
                <h1>${topic.icon} ${topic.title}</h1>
                <p style="color: var(--text-muted);">Căn cứ vào Luật Thuế 2024-2026</p>
            </div>
        `;

        if (topic.id === 'ai-assistant') {
            contentHtml += `
                <div class="social-summary" style="margin-bottom: 24px;">
                    <h3>🤖 Hỏi đáp với Trợ lý AI</h3>
                    <p>${topic.summary}</p>
                </div>
                
                <div class="chat-container">
                    <div class="chat-messages" id="chatMessages">
                        <!-- Messages loaded by JS -->
                    </div>
                    <div id="typingIndicator" class="typing-indicator" style="padding-left: 24px;">AI đang đọc luật và suy nghĩ... 🧠</div>
                    <div class="chat-input-area">
                        <input type="text" id="chatInput" class="chat-input" placeholder="Nhập câu hỏi của bạn tại đây...">
                        <button id="btnSendChat" class="btn-send">Gửi</button>
                    </div>
                </div>
                <p style="font-size: 0.8rem; color: var(--text-muted); margin-top: 12px; text-align: center; line-height: 1.6; max-width: 600px; margin-left: auto; margin-right: auto;">
                    💡 Lưu ý: Trợ lý AI ưu tiên trả lời dựa trên kho văn bản luật trong thư viện. Tuy nhiên, nội dung trả lời có thể có sai sót. Kết quả chỉ mang tính chất tham khảo. Bạn nên liên hệ trực tiếp với Chi cục thuế địa phương để được hướng dẫn chính thức cho trường hợp cụ thể của mình.
                </p>
                <div class="suggested-questions" style="display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 10px;">
                    <button class="suggest-btn" onclick="setChatInput('Tôi bán Shopee doanh thu 80tr/tháng thì nộp bao nhiêu thuế?')">Shopee 80tr/tháng?</button>
                    <button class="suggest-btn" onclick="setChatInput('Khi nào bắt buộc dùng Hóa đơn điện tử?')">Bắt buộc HĐĐT?</button>
                    <button class="suggest-btn" onclick="setChatInput('Ngưỡng miễn thuế 2026 là bao nhiêu?')">Ngưỡng miễn thuế?</button>
                    <button class="suggest-btn" onclick="setChatInput('Tôi có 2 cửa hàng, mỗi cái bán 300tr/năm thì nộp thuế không?')">2 cửa hàng 300tr?</button>
                    <button class="suggest-btn" onclick="setChatInput('Công văn hỏa tốc 2470 nói gì về hóa đơn điện tử?')">Công văn 2470?</button>
                    <button class="suggest-btn" onclick="setChatInput('Phạt bao nhiêu nếu nộp chậm tiền thuế?')">Phạt nộp chậm?</button>
                </div>
            `;
            
            wikiMainContent.innerHTML = contentHtml;
            initChatEngine();
            return;
        }

        if (topic.category === 'reference' || topic.category === 'law') {
            contentHtml += `
                <div class="social-summary">
                    <h3>📄 Thông tin tài liệu</h3>
                    <p>${topic.summary}</p>
                </div>
            `;
        } else {
            contentHtml += `
                <div class="social-summary">
                    <h3>💬 Tóm lược (Ngôn ngữ đồng nghiệp)</h3>
                    <p>${topic.summary}</p>
                </div>
    
                <h3 style="margin-bottom: 20px;">📜 Trích dẫn luật chính xác</h3>
            `;
    
            topic.content.forEach(item => {
                contentHtml += `
                    <div class="legal-quote">
                        <p>${item.text}</p>
                        <small style="display: block; margin-top: 10px; color: var(--primary); font-weight: 600;">— Nguồn: ${item.source}</small>
                    </div>
                `;
            });
        }

        if (topic.documents && topic.documents.length > 0) {
            contentHtml += `
                <h3 style="margin-top: 40px; margin-bottom: 20px;">📄 Xem toàn văn bản</h3>
                <div class="doc-links">
                    ${topic.documents.map(doc => `
                        <div class="doc-link-card" onclick="openLawDocument('${doc.name}', '${doc.path}')">
                            <div class="doc-info">
                                <h4>${doc.name}</h4>
                                <p>Nhấp để xem toàn văn bản gốc (Đã qua xử lý Viewer)</p>
                            </div>
                            <span style="font-size: 20px; color: var(--primary);">👁️</span>
                        </div>
                    `).join('')}
                </div>
            `;
        }

        // Render Related Topics (Connected Wiki)
        if (topic.relatedIds && topic.relatedIds.length > 0) {
            const relatedTopics = topic.relatedIds.map(id => WIKI_DATA.find(t => t.id === id)).filter(Boolean);
            contentHtml += `
                <div class="related-section">
                    <h3 style="font-size: 1.1rem; color: var(--text-muted); display: flex; align-items: center; gap: 8px;">
                        <span>🔗</span> Có thể bạn quan tâm (Liên kết tri thức)
                    </h3>
                    <div class="related-grid">
                        ${relatedTopics.map(rel => `
                            <a href="javascript:void(0)" class="related-card" onclick="selectTopic('${rel.id}')">
                                <span style="font-size: 1.2rem;">${rel.icon}</span>
                                <span style="font-weight: 600; font-size: 0.9rem;">${rel.title}</span>
                            </a>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        wikiMainContent.innerHTML = contentHtml;
    }

    // Open Modal and Load Markdown Document using Marked.js
    window.openLawDocument = async (name, path) => {
        modalTitle.innerText = name;
        modalBody.innerHTML = '<div style="text-align: center; padding: 60px;"><p>🧠 Đang nạp tri thức pháp luật...</p></div>';
        docModal.style.display = 'block';

        try {
            const response = await fetch(path);
            if (!response.ok) throw new Error('CORS Error / Not Found');
            const markdown = await response.text();
            
            // Use marked library for professional rendering
            modalBody.innerHTML = marked.parse(markdown);
            
        } catch (error) {
            console.error("Fetch error:", error);
            modalBody.innerHTML = `
                <div style="text-align: center; padding: 40px;">
                    <div style="font-size: 40px; margin-bottom: 20px;">🚧</div>
                    <p style="color: #ef4444; font-weight: 700; margin-bottom: 10px;">Lỗi: Không thể nạp văn bản trực tiếp</p>
                    <p style="font-size: 0.9rem; color: #64748b; margin-bottom: 24px; max-width: 400px; margin-left: auto; margin-right: auto;">
                        Trình duyệt đang chặn quyền truy cập file local (CORS). Để xem tính năng này, hãy chạy file <strong>run.py</strong> hoặc xem trên hosting.
                    </p>
                    <div style="display: flex; gap: 10px; justify-content: center;">
                        <a href="${path}" target="_blank" class="btn" style="background: var(--primary); color: white; padding: 12px 24px; text-decoration: none; border-radius: 12px; font-weight: 600;">
                            📄 Mở file gốc ngay
                        </a>
                        <button onclick="closeModal()" class="btn" style="background: #f1f5f9; padding: 12px 24px; border: none; border-radius: 12px; cursor: pointer;">Đóng</button>
                    </div>
                </div>
            `;
        }
    };

    window.closeModal = () => {
        docModal.style.display = 'none';
    };

    // Chat Engine Logic
    function initChatEngine() {
        const chatInput = document.getElementById('chatInput');
        const btnSendChat = document.getElementById('btnSendChat');
        const chatMessages = document.getElementById('chatMessages');
        const typingIndicator = document.getElementById('typingIndicator');

        // Load history
        const savedHistory = localStorage.getItem('wiki_chat_history');
        let chatHistory = savedHistory ? JSON.parse(savedHistory) : [
            { role: 'ai', text: 'Chào bạn! Tôi là trợ lý AI chuyên về Luật Thuế HKD 2026. Bạn muốn tôi giải đáp vấn đề gì về chính sách thuế, hóa đơn hay các ưu đãi năm 2026?' }
        ];

        // Clear existing messages except typing indicator
        chatMessages.innerHTML = '';
        
        const renderHistory = () => {
            chatMessages.innerHTML = '';
            chatHistory.forEach(msg => appendMessageDOM(msg.role, msg.text));
        };

        const appendMessageDOM = (role, text) => {
            const msgDiv = document.createElement('div');
            msgDiv.className = `message ${role}`;
            
            if (role === 'ai') {
                msgDiv.innerHTML = marked.parse(text);
            } else {
                msgDiv.innerText = text;
            }
            
            chatMessages.appendChild(msgDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        };

        const saveAndAppendMessage = (role, text) => {
            chatHistory.push({ role, text });
            localStorage.setItem('wiki_chat_history', JSON.stringify(chatHistory));
            appendMessageDOM(role, text);
        };

        // Render initial history
        renderHistory();

        const sendUserMessage = async () => {
            const query = chatInput.value.trim();
            if (!query) return;

            // Add user message to UI and history
            saveAndAppendMessage('user', query);
            chatInput.value = '';
            
            // Show typing indicator
            typingIndicator.style.display = 'block';
            chatMessages.scrollTop = chatMessages.scrollHeight;

            try {
                // Determine API endpoint based on environment
                const API_URL = (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' || window.location.hostname === '') 
                    ? 'http://localhost:8082/api/chat' 
                    : 'https://thue-hkd-backend.vercel.app/api/chat'; // Thay thue-hkd-backend bằng tên project Vercel của bạn
                
                const response = await fetch(API_URL, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });

                const result = await response.json();
                
                // Hide indicator and add AI message
                typingIndicator.style.display = 'none';
                if (result.success) {
                    saveAndAppendMessage('ai', result.response);
                } else {
                    saveAndAppendMessage('ai', `⚠️ Lỗi: ${result.response || 'Không thể kết nối với bộ não AI. Vui lòng thử lại.'}`);
                }
            } catch (error) {
                typingIndicator.style.display = 'none';
                console.error('AI Error:', error);
                saveAndAppendMessage('ai', `⚠️ Lỗi kết nối: ${error.message || 'Không thể kết nối với bộ não AI.'}`);
            }
        };

        btnSendChat.addEventListener('click', sendUserMessage);
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendUserMessage();
        });
    }

    window.setChatInput = (text) => {
        const chatInput = document.getElementById('chatInput');
        if (chatInput) {
            chatInput.value = text;
            chatInput.focus();
        }
    };

    renderSidebar();
});
