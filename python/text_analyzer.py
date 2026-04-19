import asyncio
from pyscript import window, document
from pyodide.ffi import create_proxy
from utils import call_gemini_api, format_bytes, setup_dropzone

current_parsed_text = ""

async def extract_text_from_txt(file):
    return await file.text()

async def extract_text_from_pdf(file):
    array_buffer = await file.arrayBuffer()
    pdf = await window.pdfjsLib.getDocument({"data": array_buffer}).promise
    text = ""
    num_pages = min(pdf.numPages, 10)
    for i in range(1, num_pages + 1):
        page = await pdf.getPage(i)
        content = await page.getTextContent()
        items = content.items
        page_text = " ".join([item.str for item in items])
        text += page_text + "\n"
    return text

async def extract_text_from_word(file):
    array_buffer = await file.arrayBuffer()
    result = await window.mammoth.extractRawText({"arrayBuffer": array_buffer})
    return result.value

def init_text_analyzer():
    text_input = document.getElementById('text-input')
    char_count = document.getElementById('char-current')
    text_upload_content = document.getElementById('text-upload-content')
    text_file_info = document.getElementById('text-file-info')
    text_file_input = document.getElementById('text-file-input')
    remove_text_file_btn = document.getElementById('remove-text-file')
    btn_analyze_text = document.getElementById('btn-analyze-text')
    text_results_panel = document.getElementById('text-results')
    text_loading = document.getElementById('text-loading')
    text_result_content = document.getElementById('text-result-content')
    
    def on_input(e):
        global current_parsed_text
        length = len(text_input.value)
        char_count.innerText = str(length)
        current_parsed_text = text_input.value
        char_count.style.color = 'var(--danger-color)' if length > 5000 else 'inherit'

    proxy_on_input = create_proxy(on_input)
    text_input.addEventListener('input', proxy_on_input, False)

    def remove_text_file(e=None):
        global current_parsed_text
        if e: e.stopPropagation()
        text_file_input.value = ''
        text_file_info.classList.add('hidden')
        text_upload_content.classList.remove('hidden')
        text_input.value = ''
        text_input.disabled = False
        char_count.innerText = '0'
        current_parsed_text = ""
        text_results_panel.classList.add('hidden')

    proxy_remove_text_file = create_proxy(remove_text_file)
    remove_text_file_btn.addEventListener('click', proxy_remove_text_file, False)

    async def handle_text_file(file):
        global current_parsed_text
        try:
            valid_extensions = ['txt', 'pdf', 'doc', 'docx']
            file_extension = file.name.split('.')[-1].lower()
            
            if file_extension not in valid_extensions:
                window.alert("Định dạng file không hợp lệ. Vui lòng chọn PDF, DOCX hoặc TXT.")
                return

            text_upload_content.classList.add('hidden')
            text_file_info.classList.remove('hidden')
            document.querySelector('#text-file-info .filename').innerText = file.name
            document.querySelector('#text-file-info .filesize').innerText = format_bytes(file.size)

            icon_el = document.querySelector('#text-file-info .file-icon')
            icon_el.className = 'fa-solid file-icon '
            if file_extension == 'pdf':
                icon_el.classList.add('fa-file-pdf')
                icon_el.style.color = '#ef4444'
            elif file_extension == 'txt':
                icon_el.classList.add('fa-file-lines')
                icon_el.style.color = '#94a3b8'
            else:
                icon_el.classList.add('fa-file-word')
                icon_el.style.color = '#3b82f6'

            text_input.disabled = True
            btn_analyze_text.disabled = True
            btn_analyze_text.innerHTML = '<span>Đang đọc file...</span> <i class="fa-solid fa-spinner fa-spin"></i>'

            if file_extension == 'txt':
                current_parsed_text = await extract_text_from_txt(file)
            elif file_extension == 'pdf':
                current_parsed_text = await extract_text_from_pdf(file)
            else:
                current_parsed_text = await extract_text_from_word(file)
                
            text_input.value = current_parsed_text[:5000]
            char_count.innerText = str(len(text_input.value))
            text_input.disabled = False
        except Exception as error:
            print("Lỗi khi đọc file:", error)
            window.alert("Không thể đọc nội dung file. Vui lòng thử lại.")
            remove_text_file()
        finally:
            btn_analyze_text.disabled = False
            btn_analyze_text.innerHTML = '<span>Phân Tích Ngay</span> <i class="fa-solid fa-wand-magic-sparkles"></i>'

    setup_dropzone('text-dropzone', 'text-file-input', lambda f: asyncio.ensure_future(handle_text_file(f)))

    async def analyze_text(e):
        global current_parsed_text
        text_to_analyze = current_parsed_text if current_parsed_text else text_input.value
        text_to_analyze = text_to_analyze.strip()

        if not text_to_analyze:
            window.alert("Vui lòng nhập văn bản hoặc tải lên file tài liệu.")
            return

        text_results_panel.classList.remove('hidden')
        text_result_content.classList.add('hidden')
        text_loading.classList.remove('hidden')
        
        try:
            prompt = f"""Bạn là chuyên gia ngôn ngữ học và AI. Nhận xét cực kỳ khắt khe đoạn chép sau, chỉ dựa vào văn phong để xem liệu nó do Human viết hay AI (GPT/Claude) viết.
\"\"\"
{text_to_analyze[:5000]}
\"\"\"
DÙNG ĐÚNG CHUẨN JSON SAU:
{{
  "aiProbability": (số nguyên 0-100),
  "humanProbability": (số nguyên 0-100),
  "grammarScore": (số nguyên 0-100 điểm ngữ nghĩa văn bản),
  "isFake": (boolean, thật là false, ai là true),
  "explanation": (chi tiết 1-2 câu tiếng Việt)
}}"""
            result = await call_gemini_api(prompt)
            
            final_ai_prob = result.get("aiProbability", 0)
            human_prob = result.get("humanProbability", 100)
            grammar_score = result.get("grammarScore", 0)
            is_ai = result.get("isFake", False)
            
            verdict_class = 'fake' if is_ai else 'real'
            verdict_icon = 'fa-robot' if is_ai else 'fa-user-check'
            verdict_text = 'Có khả năng do AI tạo ra' if is_ai else 'Có khả năng do Người viết'

            text_result_content.innerHTML = f"""
                <div class="result-header">
                    <div class="verdict {verdict_class}">
                        <i class="fa-solid {verdict_icon}"></i>
                        <span>{verdict_text}</span>
                    </div>
                    <div class="confidence-score">
                        <h2>{final_ai_prob}%</h2>
                        <p>Khả năng là AI</p>
                    </div>
                </div>
                
                <div class="metrics">
                    <div class="metric-item">
                        <div class="metric-header">
                            <span>Xác suất AI (AI Probability)</span>
                            <span>{final_ai_prob}%</span>
                        </div>
                        <div class="metric-bar-bg">
                            <div class="metric-bar-fill { 'bg-danger' if final_ai_prob > 50 else 'bg-primary' }" style="width: 0%"></div>
                        </div>
                    </div>
                    
                    <div class="metric-item">
                        <div class="metric-header">
                            <span>Xác suất con người (Human Probability)</span>
                            <span>{human_prob}%</span>
                        </div>
                        <div class="metric-bar-bg">
                            <div class="metric-bar-fill { 'bg-success' if human_prob > 50 else 'bg-primary' }" style="width: 0%; background-color: var(--success-color);"></div>
                        </div>
                    </div>
                    
                    <div class="metric-item">
                        <div class="metric-header">
                            <span>Độ hoàn hảo cú pháp & Nhịp điệu</span>
                            <span>{grammar_score}/100</span>
                        </div>
                        <div class="metric-bar-bg">
                            <div class="metric-bar-fill bg-warning" style="width: 0%"></div>
                        </div>
                    </div>
                </div>
                
                <p style="font-size: 0.9rem; color: var(--text-secondary); margin-top: 1rem; line-height: 1.5;">
                    <i class="fa-solid fa-wand-magic-sparkles" style="color:var(--accent-color)"></i> <b>Nhận xét:</b> {result.get("explanation", "Không có nhận xét.")}
                </p>
            """

            text_loading.classList.add('hidden')
            text_result_content.classList.remove('hidden')

            def animate_bars(*args):
                bars = text_result_content.querySelectorAll('.metric-bar-fill')
                bars.item(0).style.width = f"{final_ai_prob}%"
                bars.item(1).style.width = f"{human_prob}%"
                bars.item(2).style.width = f"{grammar_score}%"

            from pyodide.ffi import create_proxy
            window.setTimeout(create_proxy(animate_bars), 50)

        except Exception as err:
            print(err)
            window.alert(f"Lỗi khi kết nối tới API Gemini: {err}")
            text_loading.classList.add('hidden')

    async def wrapper_analyze_text(e):
        import asyncio
        asyncio.ensure_future(analyze_text(e))
        
    proxy_analyze_text = create_proxy(wrapper_analyze_text)
    btn_analyze_text.addEventListener('click', proxy_analyze_text, False)
