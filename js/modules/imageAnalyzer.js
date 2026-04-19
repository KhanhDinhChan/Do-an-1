import { setupDropzone, sleep, fileToBase64 } from '../utils.js';

let currentImageFile = null;

async function performELA(imgEl, quality = 0.90) {
    const canvas = document.createElement('canvas');
    canvas.width = imgEl.naturalWidth;
    canvas.height = imgEl.naturalHeight;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(imgEl, 0, 0);

    const origData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const jpegDataURL = canvas.toDataURL('image/jpeg', quality);

    return new Promise((resolve) => {
        const tempImg = new Image();
        tempImg.onload = () => {
            const canvas2 = document.createElement('canvas');
            canvas2.width = canvas.width;
            canvas2.height = canvas.height;
            const ctx2 = canvas2.getContext('2d', { willReadFrequently: true });
            ctx2.drawImage(tempImg, 0, 0);
            
            const jpegData = ctx2.getImageData(0, 0, canvas2.width, canvas2.height);

            const outCanvas = document.createElement('canvas');
            outCanvas.width = canvas.width;
            outCanvas.height = canvas.height;
            const outCtx = outCanvas.getContext('2d');
            const outData = outCtx.createImageData(canvas.width, canvas.height);

            let diffSum = 0;
            let diffMax = 0;

            for (let i = 0; i < origData.data.length; i += 4) {
                const diffR = Math.abs(origData.data[i] - jpegData.data[i]);
                const diffG = Math.abs(origData.data[i+1] - jpegData.data[i+1]);
                const diffB = Math.abs(origData.data[i+2] - jpegData.data[i+2]);
                
                const avgDiff = (diffR + diffG + diffB) / 3;
                diffSum += avgDiff;
                if(avgDiff > diffMax) diffMax = avgDiff;

                // ELA mapping (scale error by 20 to make it visible)
                outData.data[i] = Math.min(255, diffR * 20);
                outData.data[i+1] = Math.min(255, diffG * 20);
                outData.data[i+2] = Math.min(255, diffB * 20);
                outData.data[i+3] = 255;
            }

            outCtx.putImageData(outData, 0, 0);
            
            const totalPixels = outData.data.length / 4;
            const meanError = diffSum / totalPixels;

            resolve({
                elaDataURL: outCanvas.toDataURL('image/jpeg', 0.85),
                meanError: meanError,
                maxError: diffMax
            });
        };
        tempImg.src = jpegDataURL;
    });
}

function analyzeForensicsData(meanError, maxError, exifObj) {
    let manipulationProb = 10;
    const reasons = [];

    // Analyze EXIF
    let hasSuspiciousSoftware = false;
    if (exifObj) {
        if (exifObj.Software) {
            const sw = exifObj.Software.toLowerCase();
            if (sw.includes('adobe') || sw.includes('photoshop') || sw.includes('canva') || sw.includes('lightroom') || sw.includes('gimp')) {
                manipulationProb += 60;
                hasSuspiciousSoftware = true;
                reasons.push(`Metadata có chứa phần mềm chỉnh sửa: <b>${exifObj.Software}</b>`);
            }
        }
        
        // If EXIF lacks basic camera info but has a Software tag, it's highly suspect
        if (!exifObj.Make && !exifObj.Model && hasSuspiciousSoftware) {
            manipulationProb += 15;
            reasons.push("Không tìm thấy dữ liệu thương hiệu máy ảnh gốc (EXIF trống).");
        } else if (exifObj.Make) {
            reasons.push(`Phát hiện máy ảnh/thiết bị gốc: ${exifObj.Make} ${exifObj.Model || ''}`);
        }
    } else {
        // No EXIF at all - 50/50 for social media vs scrubbed fake
        manipulationProb += 20;
        reasons.push("Ảnh đã bị xóa sạch EXIF Metadata (Thường gặp trên ảnh tải từ Mạng xã hội hoặc ảnh bị ẩn thông tin).");
    }

    // Analyze ELA
    // Ideal unedited JPEGs have a uniform, very low or very high mean error depending on compression history.
    // Extremely high max error compared to mean indicates sharp injected textures (manipulation).
    const errorRatio = maxError / (meanError === 0 ? 1 : meanError);
    if (errorRatio > 40 && maxError > 100) {
        manipulationProb += 40;
        reasons.push("Phổ ELA cho thấy có điểm nén (compression) đột biến, dấu hiệu của việc chèn/ghép đối tượng khác vào ảnh gốc.");
    } else if (errorRatio < 10) {
        reasons.push("Phổ ELA phân bố nhiễu tương đối đồng đều, cho thấy ảnh có cấu trúc nén tự nhiên.");
    }

    // Ensure within 0-100 bounds
    manipulationProb = Math.min(99, Math.max(1, manipulationProb));

    return {
        prob: Math.round(manipulationProb),
        reasons: reasons
    };
}

export function initImageAnalyzer() {
    const imgDropzone = document.getElementById('img-dropzone');
    const imgFileInput = document.getElementById('img-file-input');
    const imgUploadContent = document.getElementById('img-upload-content');
    const imgPreviewContainer = document.getElementById('img-preview-container');
    const imgPreview = document.getElementById('img-preview');
    const removeImgBtn = document.getElementById('remove-img-file');
    const btnAnalyzeImg = document.getElementById('btn-analyze-img');
    const imgResultsPanel = document.getElementById('img-results');
    const imgLoading = document.getElementById('img-loading');
    const imgResultContent = document.getElementById('img-result-content');

    const handleImageFile = (file) => {
        if (!file.type.startsWith('image/')) {
            alert("File không hợp lệ. Vui lòng chọn định dạng hình ảnh (JPG, PNG, WEBP).");
            return;
        }

        if (file.size > 20 * 1024 * 1024) { 
            alert("Kích thước file quá lớn (Tối đa 20MB).");
            return;
        }

        currentImageFile = file;
        const reader = new FileReader();
        reader.onload = (e) => {
            imgPreview.src = e.target.result;
            imgUploadContent.classList.add('hidden');
            imgPreviewContainer.classList.remove('hidden');
            btnAnalyzeImg.disabled = false;
        };
        reader.readAsDataURL(file);
    };

    const removeImgFile = () => {
        imgFileInput.value = '';
        currentImageFile = null;
        imgPreviewContainer.classList.add('hidden');
        imgUploadContent.classList.remove('hidden');
        imgPreview.src = '';
        btnAnalyzeImg.disabled = true;
        imgResultsPanel.classList.add('hidden');
    };

    removeImgBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        removeImgFile();
    });

    setupDropzone(imgDropzone, imgFileInput, handleImageFile);

    btnAnalyzeImg.addEventListener('click', async () => {
        if (!currentImageFile) return;

        imgResultsPanel.classList.remove('hidden');
        imgResultContent.classList.add('hidden');
        imgLoading.classList.remove('hidden');

        try {
            document.querySelector('#img-loading p').innerText = "Đang phân tích siêu dữ liệu EXIF...";
            await sleep(500); // Visual pause

            // 1. Get EXIF Data
            let exifData = null;
            try {
                if (window.exifr) {
                    exifData = await exifr.parse(currentImageFile);
                }
            } catch (exifErr) {
                console.log("No EXIF found or error parsing EXIF.");
            }

            document.querySelector('#img-loading p').innerText = "Đang nén biểu đồ Mức Lỗi (ELA)...";
            await sleep(500);

            // 2. Perform ELA
            const elaResult = await performELA(imgPreview, 0.90);

            // 3. Analyze factors together
            const analysis = analyzeForensicsData(elaResult.meanError, elaResult.maxError, exifData);
            
            const isFake = analysis.prob > 60;
            const verdictClass = isFake ? 'fake' : 'real';
            const verdictIcon = isFake ? 'fa-triangle-exclamation' : 'fa-check-circle';
            const verdictText = isFake ? 'Phát hiện rủi ro (Nhiều dấu vết chỉnh sửa)' : 'Hình ảnh tự nhiên, ít dấu vết can thiệp.';

            // Render Results
            imgResultContent.innerHTML = `
                <div class="result-header">
                    <div class="verdict ${verdictClass}">
                        <i class="fa-solid ${verdictIcon}"></i>
                        <span>${verdictText}</span>
                    </div>
                    <div class="confidence-score">
                        <h2>${analysis.prob}%</h2>
                        <p>Xác suất bị chỉnh sửa (Fake)</p>
                    </div>
                </div>
                
                <div class="metrics">
                    <div class="metric-item">
                        <div class="metric-header">
                            <span>Chỉ số thao túng & Chỉnh sửa (Manipulation Score)</span>
                            <span>${analysis.prob}%</span>
                        </div>
                        <div class="metric-bar-bg">
                            <div class="metric-bar-fill ${analysis.prob > 50 ? 'bg-danger' : 'bg-primary'}" style="width: 0%"></div>
                        </div>
                    </div>
                </div>

                <div style="display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 1.5rem;">
                    <!-- ELA Visualizer -->
                    <div style="flex: 1; min-width: 300px; background: rgba(0,0,0,0.3); border-radius: 8px; padding: 1rem; border: 1px solid var(--panel-border);">
                        <h4 style="margin-bottom: 0.5rem; color: var(--accent-color); font-size: 0.95rem;">Bản đồ Mức Lỗi (ELA X-Ray)</h4>
                        <img src="${elaResult.elaDataURL}" style="width: 100%; border-radius: 4px; box-shadow: 0 4px 6px rgba(0,0,0,0.4);" />
                        <p style="font-size: 0.8rem; color: var(--text-secondary); margin-top: 0.5rem;">Vùng có các điểm sáng chói hơn bất thường (như màu cầu vồng/trắng lốm đốm cục bộ) so với phần tối xung quanh là vùng vừa được chèn ghép thêm và chưa đồng nhất nén.</p>
                    </div>
                    
                    <!-- EXIF & Breakdown -->
                    <div style="flex: 1; min-width: 300px; background: rgba(0,0,0,0.3); border-radius: 8px; padding: 1rem; border: 1px solid var(--panel-border);">
                        <h4 style="margin-bottom: 0.5rem; color: var(--accent-color); font-size: 0.95rem;">Chi tiết điều tra (Forensics Log)</h4>
                        <ul style="font-size: 0.85rem; color: var(--text-primary); margin-left: 1.2rem; line-height: 1.6;">
                            ${analysis.reasons.map(r => `<li>${r}</li>`).join('')}
                        </ul>
                        
                        <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px dotted var(--panel-border);">
                            <strong style="display:block; margin-bottom:0.5rem; font-size: 0.85rem; color:var(--text-secondary);">Thống kê Toán Học ELA:</strong>
                            <div style="display:flex; justify-content: space-between; font-size: 0.8rem;">
                                <span>Sai số trung bình: ${elaResult.meanError.toFixed(2)}</span>
                                <span>Độ chệch cực đại (Max): ${elaResult.maxError.toFixed(1)}</span>
                            </div>
                        </div>
                    </div>
                </div>
            `;

            imgLoading.classList.add('hidden');
            imgResultContent.classList.remove('hidden');

            setTimeout(() => {
                const bars = imgResultContent.querySelectorAll('.metric-bar-fill');
                bars[0].style.width = `${analysis.prob}%`;
            }, 50);

        } catch (err) {
            console.error(err);
            alert("Lỗi khi phân tích hình ảnh: " + err.message);
            imgLoading.classList.add('hidden');
        }
    });
}
