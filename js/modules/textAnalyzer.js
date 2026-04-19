import { formatBytes, setupDropzone, callGeminiAPIText } from '../utils.js';
import { tokenizeVietnamese, advancedTokenize, extractNamedEntities, normalizeVietnamese, detectVietnameseConfidence } from './vietnameseNLP.js';
import { analyzeStyle, highlightSuspiciousText } from './styleAnalyzer.js';
import { checkConsensus } from './consensusChecker.js';
import { detectAIGenerated, identifyAIModel } from './aiDetector.js';

let currentParsedText = "";

// ==== CONFIGURATION ==== //
const GOOGLE_CSE_API_KEY = "AIzaSyALA8NpyCuJDcxN6F4t0X29XS-vXQ8eXRY";
const GOOGLE_CUSTOM_SEARCH_ENGINE_ID = "f6e10e362201244f3";
const FLASK_API_URL = "http://localhost:5000/api/predict";

// ==== FLASK API FUNCTION ==== //
async function callFlaskAPI(text) {
    try {
        console.log("Calling Flask API...");
        const response = await fetch(FLASK_API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) {
            console.warn(`Flask API Error: ${response.status}`);
            return null;
        }
        
        const data = await response.json();
        console.log("Flask API Response:", data);
        return data;
    } catch (error) {
        console.error("Flask API Error:", error);
        return null;
    }
}

// === Parsers === //
async function extractTextFromPDF(file) {
    const arrayBuffer = await file.arrayBuffer();
    const pdf = await window.pdfjsLib.getDocument({ data: arrayBuffer }).promise;
    let text = '';
    const numPages = Math.min(pdf.numPages, 10);
    for (let i = 1; i <= numPages; i++) {
        const page = await pdf.getPage(i);
        const content = await page.getTextContent();
        const pageText = content.items.map(item => item.str).join(' ');
        text += pageText + '\n';
    }
    return text;
}

async function extractTextFromWord(file) {
    const arrayBuffer = await file.arrayBuffer();
    const result = await window.mammoth.extractRawText({ arrayBuffer: arrayBuffer });
    return result.value;
}

export function initTextAnalyzer() {
    const textInput = document.getElementById('text-input');
    const charCount = document.getElementById('char-current');
    const textDropzone = document.getElementById('text-dropzone');
    const textFileInput = document.getElementById('text-file-input');
    const textUploadContent = document.getElementById('text-upload-content');
    const textFileInfo = document.getElementById('text-file-info');
    const removeTextFileBtn = document.getElementById('remove-text-file');
    const btnAnalyzeText = document.getElementById('btn-analyze-text');
    const textResultsPanel = document.getElementById('text-results');
    const textLoading = document.getElementById('text-loading');
    const textResultContent = document.getElementById('text-result-content');

    textInput.addEventListener('input', () => {
        const length = textInput.innerText.length;
        charCount.innerText = length;
        currentParsedText = textInput.innerText;
        charCount.style.color = length > 5000 ? 'var(--danger-color)' : 'inherit';
    });

    const removeTextFile = () => {
        textFileInput.value = '';
        textFileInfo.classList.add('hidden');
        textUploadContent.classList.remove('hidden');
        textInput.innerHTML = '';
        textInput.setAttribute('contenteditable', 'true');
        charCount.innerText = '0';
        currentParsedText = "";
        textResultsPanel.classList.add('hidden');
    };

    removeTextFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        removeTextFile();
    });

    const handleTextFile = async (file) => {
        const validTypes = ['text/plain', 'application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
        const fileExtension = file.name.split('.').pop().toLowerCase();
        
        if (!validTypes.includes(file.type) && !['txt', 'pdf', 'doc', 'docx'].includes(fileExtension)) {
            alert("Định dạng file không hợp lệ. Vui lòng chọn PDF, DOCX hoặc TXT.");
            return;
        }

        textUploadContent.classList.add('hidden');
        textFileInfo.classList.remove('hidden');
        document.querySelector('#text-file-info .filename').innerText = file.name;
        document.querySelector('#text-file-info .filesize').innerText = formatBytes(file.size);

        const iconEl = document.querySelector('#text-file-info .file-icon');
        iconEl.className = 'fa-solid file-icon ';
        if (fileExtension === 'pdf') {
            iconEl.classList.add('fa-file-pdf');
            iconEl.style.color = '#ef4444';
        } else if (fileExtension === 'txt') {
            iconEl.classList.add('fa-file-lines');
            iconEl.style.color = '#94a3b8';
        } else {
            iconEl.classList.add('fa-file-word');
            iconEl.style.color = '#3b82f6';
        }

        textInput.setAttribute('contenteditable', 'false');
        btnAnalyzeText.disabled = true;
        btnAnalyzeText.innerHTML = '<span>Đang đọc file...</span> <i class="fa-solid fa-spinner fa-spin"></i>';

        try {
            if (fileExtension === 'txt') {
                currentParsedText = await file.text();
            } else if (fileExtension === 'pdf') {
                currentParsedText = await extractTextFromPDF(file);
            } else if (['doc', 'docx'].includes(fileExtension)) {
                currentParsedText = await extractTextFromWord(file);
            }
            
            textInput.innerText = currentParsedText.substring(0, 5000);
            charCount.innerText = textInput.innerText.length;
            textInput.setAttribute('contenteditable', 'true');
        } catch (error) {
            console.error(error);
            alert("Không thể đọc nội dung file. Vui lòng thử lại.");
            removeTextFile();
        }

        btnAnalyzeText.disabled = false;
        btnAnalyzeText.innerHTML = '<span>Phân Tích Ngay</span> <i class="fa-solid fa-wand-magic-sparkles"></i>';
    };

    setupDropzone(textDropzone, textFileInput, handleTextFile);

    btnAnalyzeText.addEventListener('click', async () => {
        let textToAnalyze = textInput.innerText.trim();

        if (!textToAnalyze) {
            alert("Vui lòng nhập văn bản hoặc tải lên file tài liệu.");
            return;
        }

        textResultsPanel.classList.remove('hidden');
        textResultContent.classList.add('hidden');
        textLoading.classList.remove('hidden');
        textLoading.innerHTML = '<div style="text-align: center;"><p>🔍 Phân tích văn bản...</p></div>';
        
        try {
            // Step 1: Vietnamese NLP Analysis
            console.log("Step 1: Vietnamese NLP Analysis...");
            const vietnamTokens = advancedTokenize(textToAnalyze);
            const entities = extractNamedEntities(textToAnalyze);
            const vietnameseConfidence = detectVietnameseConfidence(textToAnalyze);
            
            // Step 2: Style Analysis (Clickbait, Sensational, etc.)
            console.log("Step 2: Style Analysis...");
            const styleResult = await analyzeStyle(textToAnalyze);
            
            // Step 3: AI Detection Analysis
            console.log("Step 3: AI Detection Analysis...");
            const aiResult = await detectAIGenerated(textToAnalyze);
            const aiModelId = identifyAIModel(textToAnalyze);
            
            // Step 4: Consensus Check (Fact Verification)
            console.log("Step 4: Consensus Check...");
            const consensusResult = await checkConsensus(textToAnalyze, {
                apiKey: GOOGLE_CSE_API_KEY,
                engineId: GOOGLE_CUSTOM_SEARCH_ENGINE_ID
            });
            
            // Step 5: Flask ML Model
            console.log("Step 5: Flask ML Model...");
            const flaskResult = await callFlaskAPI(textToAnalyze);
            
            // Calculate composite score
            let finalScore = 50; // Default baseline
            let mlConfidence = 0.5;
            let mlPrediction = 'N/A';
            
            if (flaskResult && flaskResult.status === 'success') {
                const { prediction, confidence, scores } = flaskResult;
                mlPrediction = prediction;
                mlConfidence = confidence / 100;
                
                // ML score: if Real, it's trustworthy; if Fake, it's not
                finalScore = prediction === 'Real' ? confidence : (100 - confidence);
            }
            
            // Apply penalties
            finalScore -= styleResult.penalty;
            finalScore -= Math.min(20, aiResult.aiProbability / 3); // Cap at 20 points penalty
            
            // Apply bonuses
            finalScore += consensusResult.bonus;
            
            // Clamp 0-100
            finalScore = Math.max(0, Math.min(100, finalScore));
            
            // Determine verdict
            let verdictText, verdictClass, verdictIcon;
            if (finalScore >= 75) {
                verdictText = '✓ Uy Tín & Có Thật';
                verdictClass = 'real';
                verdictIcon = 'fa-check-circle';
            } else if (finalScore >= 50) {
                verdictText = '⚠️ Cảnh Báo';
                verdictClass = 'mixed';
                verdictIcon = 'fa-triangle-exclamation';
            } else {
                verdictText = '✗ Nghi Ngờ Thông Tin Giả';
                verdictClass = 'fake';
                verdictIcon = 'fa-exclamation-triangle';
            }
            
            // Build detailed analysis HTML
            let analysisHTML = `
                <div class="result-header">
                    <div class="verdict ${verdictClass}">
                        <i class="fa-solid ${verdictIcon}"></i>
                        <span>${verdictText}</span>
                    </div>
                    <div class="confidence-score">
                        <h2>${finalScore.toFixed(0)} / 100</h2>
                        <p>TrusScore (Điểm Uy Tín)</p>
                    </div>
                </div>
                
                <!-- ML Model Results -->
                <div style="background: rgba(100, 150, 255, 0.1); border-left: 4px solid #6496ff; border-radius: 4px; padding: 0.8rem; margin-bottom: 1rem;">
                    <h5 style="margin: 0 0 0.5rem 0; color: #6496ff; font-size: 0.95rem;">🤖 ML Model (TF-IDF + Naive Bayes)</h5>
                    <div style="font-size: 0.85rem; color: var(--text-primary);">
                        <p style="margin: 0.3rem 0;"><strong>Dự đoán:</strong> ${mlPrediction}</p>
                        <p style="margin: 0.3rem 0;"><strong>Độ tự tin:</strong> ${(mlConfidence * 100).toFixed(1)}%</p>
            `;
            
            if (flaskResult && flaskResult.scores) {
                analysisHTML += `
                        <p style="margin: 0.3rem 0;">• Real Score: ${flaskResult.scores.Real.toFixed(1)}%</p>
                        <p style="margin: 0.3rem 0;">• Fake Score: ${flaskResult.scores.Fake.toFixed(1)}%</p>
                `;
            }
            
            analysisHTML += `
                    </div>
                </div>
                
                <!-- AI Detection Results -->
                <div style="background: rgba(255, 150, 100, 0.1); border-left: 4px solid #ff9664; border-radius: 4px; padding: 0.8rem; margin-bottom: 1rem;">
                    <h5 style="margin: 0 0 0.5rem 0; color: #ff9664; font-size: 0.95rem;">🔬 AI Detection</h5>
                    <div style="font-size: 0.85rem; color: var(--text-primary);">
                        <p style="margin: 0.3rem 0;"><strong>AI Probability:</strong> ${aiResult.aiProbability.toFixed(1)}%</p>
                        <p style="margin: 0.3rem 0;"><strong>Possible Model:</strong> ${aiModelId.possibleModel}</p>
                        <p style="margin: 0.3rem 0;"><strong>Main Indicators:</strong> ${aiResult.indicators.slice(0, 3).join(', ')}</p>
                    </div>
                </div>
                
                <!-- Style Analysis Results -->
                <div style="background: rgba(200, 150, 255, 0.1); border-left: 4px solid #c896ff; border-radius: 4px; padding: 0.8rem; margin-bottom: 1rem;">
                    <h5 style="margin: 0 0 0.5rem 0; color: #c896ff; font-size: 0.95rem;">📝 Style Analysis</h5>
                    <div style="font-size: 0.85rem; color: var(--text-primary);">
            `;
            
            if (styleResult.flags && styleResult.flags.length > 0) {
                styleResult.flags.forEach(flag => {
                    analysisHTML += `<p style="margin: 0.3rem 0;">• ${flag}</p>`;
                });
            } else {
                analysisHTML += `<p style="margin: 0.3rem 0;">✓ Phong cách bình thường, không phát hiện thao túng</p>`;
            }
            
            analysisHTML += `
                        <p style="margin: 0.5rem 0 0 0;"><strong>Penalty Points:</strong> -${styleResult.penalty}</p>
                    </div>
                </div>
                
                <!-- Consensus Verification Results -->
                <div style="background: rgba(100, 255, 150, 0.1); border-left: 4px solid #64ff96; border-radius: 4px; padding: 0.8rem; margin-bottom: 1rem;">
                    <h5 style="margin: 0 0 0.5rem 0; color: #64ff96; font-size: 0.95rem;">✓ Fact Verification</h5>
                    <div style="font-size: 0.85rem; color: var(--text-primary);">
                        <p style="margin: 0.3rem 0;"><strong>Verified:</strong> ${consensusResult.verified ? '✓ Yes' : '✗ No'}</p>
                        <p style="margin: 0.3rem 0;"><strong>Confidence:</strong> ${consensusResult.confidence}%</p>
                        <p style="margin: 0.3rem 0;"><strong>Bonus Points:</strong> +${consensusResult.bonus}</p>
            `;
            
            if (consensusResult.sources && consensusResult.sources.length > 0) {
                analysisHTML += `<p style="margin: 0.3rem 0;"><strong>Top Sources:</strong></p>`;
                consensusResult.sources.slice(0, 2).forEach(source => {
                    analysisHTML += `<p style="margin: 0.2rem 0 0.2rem 1rem; font-size: 0.8rem;">• ${source}</p>`;
                });
            }
            
            analysisHTML += `
                    </div>
                </div>
                
                <!-- Named Entities Detection -->
                <div style="background: rgba(255, 200, 100, 0.1); border-left: 4px solid #ffc864; border-radius: 4px; padding: 0.8rem; margin-bottom: 1rem;">
                    <h5 style="margin: 0 0 0.5rem 0; color: #ffc864; font-size: 0.95rem;">📍 Named Entities</h5>
                    <div style="font-size: 0.85rem; color: var(--text-primary);">
            `;
            
            const entityTypes = ['LOCATION', 'ORGANIZATION', 'PERSON', 'NUMBER'];
            let hasEntities = false;
            entityTypes.forEach(type => {
                if (entities[type] && entities[type].length > 0) {
                    hasEntities = true;
                    analysisHTML += `<p style="margin: 0.3rem 0;"><strong>${type}:</strong> ${entities[type].slice(0, 3).join(', ')}</p>`;
                }
            });
            
            if (!hasEntities) {
                analysisHTML += `<p style="margin: 0.3rem 0;">ℹ️ Không phát hiện các thực thể cụ thể</p>`;
            }
            
            analysisHTML += `
                    </div>
                </div>
                
                <p style="font-size: 0.8rem; color: var(--text-secondary); margin-top: 1rem; text-align: center; line-height: 1.5;">
                    <i class="fa-solid fa-microchip"></i> Phân tích toàn diện: ML + NLP + Kiểm chứng nguồn
                </p>
            `;
            
            textResultContent.innerHTML = analysisHTML;
            
            // Highlight suspicious text using styleAnalyzer
            if (styleResult.redWords && styleResult.redWords.length > 0) {
                const highlightHTML = await highlightSuspiciousText(textToAnalyze, styleResult.redWords);
                textInput.innerHTML = highlightHTML;
            }
            
            textLoading.classList.add('hidden');
            textResultContent.classList.remove('hidden');

        } catch (err) {
            console.error(err);
            textLoading.innerHTML = `<div style="text-align: center; color: #ff6464;"><p>❌ Lỗi: ${err.message}</p></div>`;
        }
    });
}
