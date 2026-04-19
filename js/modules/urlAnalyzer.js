import { callGeminiAPIText } from '../utils.js';

export function initUrlAnalyzer() {
    const urlInput = document.getElementById('url-input');
    const btnAnalyzeUrl = document.getElementById('btn-analyze-url');
    const urlResultsPanel = document.getElementById('url-results');
    const urlLoading = document.getElementById('url-loading');
    const urlResultContent = document.getElementById('url-result-content');

    // Function to check if URL is a valid format structure
    const isValidUrl = (urlString) => {
        try {
            return Boolean(new URL(urlString));
        } catch(e){
            return false;
        }
    };

    btnAnalyzeUrl.addEventListener('click', async () => {
        let urlStr = urlInput.value.trim();

        if (!urlStr) {
            alert("Vui lòng dán một đường link (URL) để tiến hành kiểm tra.");
            return;
        }

        if (!isValidUrl(urlStr)) {
            // Attempt to fix missing protocol
            if (!urlStr.startsWith('http')) {
                urlStr = 'https://' + urlStr;
            }
            if (!isValidUrl(urlStr)) {
                alert("Đường dẫn URL không hợp lệ. Vui lòng kiểm tra lại (VD: https://facebook.com/...)");
                return;
            }
        }

        urlResultsPanel.classList.remove('hidden');
        urlResultContent.classList.add('hidden');
        urlLoading.classList.remove('hidden');

        try {
            // Since this app has no actual server to scrape the URL content cleanly without CORS setup,
            // we will simulate the functionality by passing the URL to Gemini to analyze the platform, 
            // the domain authenticity, and possible intent based on typical patterns.
            
            const prompt = `Bạn là chuyên gia phân tích tin giả rà soát không gian mạng. Hãy xem xét đường link này: ${urlStr}
Hãy đánh giá mức độ rủi ro tin giả/độ uy tín chỉ dựa vào định dạng đường link (URL), Nền tảng phát hành bài viết, và thói quen thao túng dư luận trên nền tảng đó.
Ví dụ: 
- Nền tảng TikTok hoặc reels có thuật toán dễ lan truyền tin giả, deepfake (Rủi ro cao).
- Domain lạ, báo lá cải, lừa đảo có cấu trúc lạ (Rủi ro rất cao).
- Báo điện tử chính thống uy tín (Rủi ro thấp).
- Không thể truy cập nội dung cụ thể qua URL, nhưng hãy đưa ra đánh giá dựa vào domain và profile (nếu có trong link).

DÙNG ĐÚNG CHUẨN JSON SAU:
{
  "fakeProbability": (số nguyên 0-100 đánh giá nguy cơ chứa tin giả/thao túng của URL này),
  "platform": (tên nền tảng, VD: Facebook, TikTok, Báo mạng, Khác...),
  "isRisk": (boolean, rủi ro cao là true, an toàn là false),
  "explanation": (nhận xét 2-3 câu tiếng Việt về nền tảng và độ xác thực)
}`;
            
            const result = await callGeminiAPIText(prompt);
            
            const fakeProb = result.fakeProbability || 0;
            const isRisk = result.isRisk;
            const platform = result.platform || "Không rõ";
            
            const verdictClass = isRisk ? 'fake' : 'real';
            const verdictIcon = isRisk ? 'fa-triangle-exclamation' : 'fa-check-circle';
            const verdictText = isRisk ? 'Nguồn Tin Rủi Ro Cao' : 'Nguồn Tin Tương Đối An Toàn';

            urlResultContent.innerHTML = `
                <div class="result-header">
                    <div class="verdict ${verdictClass}">
                        <i class="fa-solid ${verdictIcon}"></i>
                        <span>${verdictText}</span>
                    </div>
                    <div class="confidence-score">
                        <h2>${fakeProb}%</h2>
                        <p>Xác Suất Nguy Cơ</p>
                    </div>
                </div>
                
                <div class="metrics">
                    <div class="metric-item">
                        <div class="metric-header">
                            <span>Chỉ số Cảnh Báo (Fake/Risk Probability)</span>
                            <span>${fakeProb}%</span>
                        </div>
                        <div class="metric-bar-bg">
                            <div class="metric-bar-fill ${fakeProb > 50 ? 'bg-danger' : 'bg-success'}" style="width: 0%; background-color: ${fakeProb <= 50 ? 'var(--success-color)' : 'var(--danger-color)'};"></div>
                        </div>
                    </div>
                </div>
                
                <div style="margin-top: 1rem; background: rgba(0,0,0,0.3); border-radius: 8px; padding: 1rem; border: 1px solid var(--panel-border);">
                    <p style="font-size: 0.95rem; color: var(--text-primary); margin-bottom: 0.5rem;">
                        <i class="fa-solid fa-globe" style="color: #3b82f6;"></i> <b>Nền tảng / Domain:</b> ${platform}
                    </p>
                    <p style="font-size: 0.9rem; color: var(--text-secondary); line-height: 1.5;">
                        <i class="fa-solid fa-wand-magic-sparkles" style="color:var(--accent-color)"></i> <b>Đánh giá:</b> ${result.explanation || 'Không có nhận dạng nào.'}
                    </p>
                </div>
            `;

            urlLoading.classList.add('hidden');
            urlResultContent.classList.remove('hidden');

            setTimeout(() => {
                const bars = urlResultContent.querySelectorAll('.metric-bar-fill');
                if (bars && bars[0]) {
                    bars[0].style.width = `${fakeProb}%`;
                }
            }, 50);

        } catch (err) {
            console.error(err);
            alert("Lỗi khi kết nối tới API: " + err.message);
            urlLoading.classList.add('hidden');
        }
    });
}
