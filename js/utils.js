export const formatBytes = (bytes, decimals = 2) => {
    if (!+bytes) return '0 Bytes';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
};

export const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

export const fileToBase64 = (file) => new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = error => reject(error);
});

export const setupDropzone = (dropzone, fileInput, fileHandler) => {
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => {
            dropzone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => {
            dropzone.classList.remove('dragover');
        }, false);
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            fileHandler(files[0]);
        }
    });

    fileInput.addEventListener('change', function() {
        if (this.files && this.files.length > 0) {
            fileHandler(this.files[0]);
        }
    });

    dropzone.addEventListener('click', (e) => {
        // Prevent triggering if clicked on a specific button inside that has its own handler or is the remove button
        if (e.target.tagName !== 'BUTTON' && !e.target.closest('button.btn-icon')) {
            fileInput.click();
        }
    });
};

const GEMINI_API_KEY = "AIzaSyCRwgA5uv2CMF-hGdc-0i2FXvAM4gOmNko";

export async function callGeminiAPIText(promptText) {
    const geminiUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=${GEMINI_API_KEY}`;
    const requestBody = {
        contents: [{ parts: [{ text: promptText }] }],
        generationConfig: {
            temperature: 0.2,
            responseMimeType: "application/json"
        }
    };
    const response = await fetch(geminiUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody)
    });
    if (!response.ok) throw new Error(`Lỗi API: ${response.status}`);
    const data = await response.json();
    const candidateText = data.candidates[0].content.parts[0].text;
    try {
        return JSON.parse(candidateText.match(/\{[\s\S]*\}/)[0]);
    } catch (e) {
        throw new Error("Gemini API không trả về định dạng JSON hợp lệ.");
    }
}

