document.addEventListener('DOMContentLoaded', () => {
    const topicList = document.getElementById('topicList');
    const wikiMainContent = document.getElementById('wikiMainContent');
    const docModal = document.getElementById('docModal');
    const modalTitle = document.getElementById('modalTitle');
    const modalBody = document.getElementById('modalBody');
    const searchInput = document.getElementById('searchInput');

    let currentSelectedId = null;

    // Render Sidebar Topics
    function renderSidebar(filteredData = WIKI_DATA) {
        topicList.innerHTML = filteredData.map(topic => `
            <li class="topic-item ${topic.id === currentSelectedId ? 'active' : ''}" data-id="${topic.id}">
                <span>${topic.icon}</span>
                ${topic.title}
            </li>
        `).join('');

        if (filteredData.length === 0) {
            topicList.innerHTML = '<li style="padding: 12px; color: var(--text-muted); font-size: 0.9rem;">Không tìm thấy kết quả...</li>';
        }

        // Event Listeners for topics
        document.querySelectorAll('.topic-item').forEach(item => {
            item.addEventListener('click', () => {
                const id = item.dataset.id;
                selectTopic(id);
            });
        });
    }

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
                        <div class="message ai">
                            Chào bạn! Tôi là trợ lý AI chuyên về Luật Thuế HKD 2026. Bạn muốn tôi giải đáp vấn đề gì về chính sách thuế, hóa đơn hay các ưu đãi năm 2026?
                        </div>
                    </div>
                    <div id="typingIndicator" class="typing-indicator" style="padding-left: 24px;">AI đang đọc luật và suy nghĩ... 🧠</div>
                    <div class="chat-input-area">
                        <input type="text" id="chatInput" class="chat-input" placeholder="Nhập câu hỏi của bạn tại đây...">
                        <button id="btnSendChat" class="btn-send">Gửi</button>
                    </div>
                </div>
                <p style="font-size: 0.8rem; color: var(--text-muted); margin-top: 12px; text-align: center;">
                    💡 Lưu ý: Trợ lý AI ưu tiên trả lời dựa trên kho văn bản luật trong thư viện.
                </p>
            `;
            
            wikiMainContent.innerHTML = contentHtml;
            initChatEngine();
            return;
        }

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

        contentHtml += `
            <h3 style="margin-top: 40px; margin-bottom: 20px;">📄 Văn bản pháp lý liên quan</h3>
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

        const sendUserMessage = async () => {
            const query = chatInput.value.trim();
            if (!query) return;

            // Add user message to UI
            appendMessage('user', query);
            chatInput.value = '';
            
            // Show typing indicator
            typingIndicator.style.display = 'block';
            chatMessages.scrollTop = chatMessages.scrollHeight;

            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });

                const result = await response.json();
                
                // Hide indicator and add AI message
                typingIndicator.style.display = 'none';
                if (result.success) {
                    appendMessage('ai', result.response);
                } else {
                    appendMessage('ai', '⚠️ Có lỗi xảy ra khi kết nối với bộ não AI. Vui lòng thử lại.');
                }
            } catch (error) {
                typingIndicator.style.display = 'none';
                appendMessage('ai', '❌ Lỗi kết nối server: ' + error.message);
            }
        };

        const appendMessage = (role, text) => {
            const msgDiv = document.createElement('div');
            msgDiv.className = `message ${role}`;
            msgDiv.innerText = text;
            chatMessages.appendChild(msgDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        };

        btnSendChat.addEventListener('click', sendUserMessage);
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendUserMessage();
        });
    }

    renderSidebar();
});
