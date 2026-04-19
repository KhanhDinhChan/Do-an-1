import io
import math
import asyncio
from PIL import Image, ImageChops, ExifTags
from pyscript import window, document
import js
from pyodide.ffi import create_proxy
from utils import setup_dropzone

current_image_file = None

def get_exif_data(img):
    exif = {}
    if "exif" in img.info:
        try:
            exif_dict = img.getexif()
            if exif_dict:
                for k, v in exif_dict.items():
                    tag = ExifTags.TAGS.get(k, k)
                    exif[tag] = v
        except Exception as e:
            print("Error reading EXIF:", e)
    return exif

async def file_to_bytes(file):
    array_buffer = await file.arrayBuffer()
    return array_buffer.to_bytes()

def calculate_ela(image_bytes, quality=90):
    original = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    
    # Save at lower quality
    resaved_io = io.BytesIO()
    original.save(resaved_io, "JPEG", quality=quality)
    resaved_io.seek(0)
    resaved = Image.open(resaved_io)
    
    # Calculate difference
    ela_img = ImageChops.difference(original, resaved)
    
    # Calculate Extrema / scale up the difference 
    extrema = ela_img.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    if max_diff == 0:
        max_diff = 1
    
    # Scale difference using point lookup
    scale = 255.0 / max_diff
    ela_img = ela_img.point(lambda i: i * scale)
    
    # Save ELA to base64 data uri
    out_io = io.BytesIO()
    ela_img.save(out_io, format="JPEG", quality=85)
    b64_str = window.btoa(js.String.fromCharCode.apply(None, window.Uint8Array.new(out_io.getvalue())))
    data_url = f"data:image/jpeg;base64,{b64_str}"
    
    # Optional: Calculate mean error exactly
    import stat
    from PIL import ImageStat
    stat = ImageStat.Stat(ImageChops.difference(original, resaved))
    mean_error = sum(stat.mean) / len(stat.mean)
    
    return {
        "data_url": data_url,
        "max_error": max_diff,
        "mean_error": mean_error
    }

def analyze_forensics_data(mean_error, max_error, exif_data):
    prob = 10
    reasons = []

    has_suspicious_software = False
    
    if exif_data:
        software = str(exif_data.get("Software", "")).lower()
        if any(x in software for x in ['adobe', 'photoshop', 'canva', 'lightroom', 'gimp']):
            prob += 60
            has_suspicious_software = True
            reasons.append(f"Metadata có chứa phần mềm chỉnh sửa: <b>{exif_data['Software']}</b>")
            
        make = exif_data.get("Make")
        model = exif_data.get("Model")
        
        if not make and not model and has_suspicious_software:
            prob += 15
            reasons.append("Không tìm thấy dữ liệu thương hiệu máy ảnh gốc (EXIF trống).")
        elif make:
            reasons.append(f"Phát hiện máy ảnh/thiết bị gốc: {make} {model or ''}")
    else:
        prob += 20
        reasons.append("Ảnh đã bị xóa sạch EXIF Metadata (Thường gặp trên ảnh tải từ Mạng xã hội hoặc ảnh bị ẩn thông tin).")

    # ELA Analysis
    error_ratio = max_error / (mean_error if mean_error > 0 else 1)
    if error_ratio > 40 and max_error > 15: # Pillow difference is unscaled, max is 255
        prob += 40
        reasons.append("Phổ ELA cho thấy có điểm nén (compression) đột biến, dấu hiệu của việc chèn/ghép đối tượng khác vào ảnh gốc.")
    elif error_ratio < 10:
        reasons.append("Phổ ELA phân bố nhiễu tương đối đồng đều, cho thấy ảnh có cấu trúc nén tự nhiên.")

    prob = min(99, max(1, prob))
    
    return {
        "prob": prob,
        "reasons": reasons
    }

def init_image_analyzer():
    img_dropzone = document.getElementById('img-dropzone')
    img_file_input = document.getElementById('img-file-input')
    img_upload_content = document.getElementById('img-upload-content')
    img_preview_container = document.getElementById('img-preview-container')
    img_preview = document.getElementById('img-preview')
    remove_img_btn = document.getElementById('remove-img-file')
    btn_analyze_img = document.getElementById('btn-analyze-img')
    img_results_panel = document.getElementById('img-results')
    img_loading = document.getElementById('img-loading')
    img_result_content = document.getElementById('img-result-content')
    
    def remove_img_file(e=None):
        global current_image_file
        if e: e.stopPropagation()
        img_file_input.value = ''
        current_image_file = None
        img_preview_container.classList.add('hidden')
        img_upload_content.classList.remove('hidden')
        img_preview.src = ''
        btn_analyze_img.disabled = True
        img_results_panel.classList.add('hidden')

    remove_img_btn.addEventListener('click', create_proxy(remove_img_file), False)

    def on_img_load(e):
        img_preview.src = e.target.result
        img_upload_content.classList.add('hidden')
        img_preview_container.classList.remove('hidden')
        btn_analyze_img.disabled = False

    def handle_image_file(file):
        global current_image_file
        if not file.type.startswith("image/"):
            window.alert("File không hợp lệ. Vui lòng chọn định dạng hình ảnh (JPG, PNG, WEBP).")
            return
            
        if file.size > 20 * 1024 * 1024:
            window.alert("Kích thước file quá lớn (Tối đa 20MB).")
            return
            
        current_image_file = file
        reader = window.FileReader.new()
        reader.onload = create_proxy(on_img_load)
        reader.readAsDataURL(file)

    setup_dropzone('img-dropzone', 'img-file-input', handle_image_file)

    async def analyze_img(e):
        global current_image_file
        if not current_image_file:
            return

        img_results_panel.classList.remove('hidden')
        img_result_content.classList.add('hidden')
        img_loading.classList.remove('hidden')

        try:
            document.querySelector('#img-loading p').innerText = "Đang phân tích siêu dữ liệu EXIF..."
            await asyncio.sleep(0.5)

            # File to bytes
            image_bytes = await file_to_bytes(current_image_file)
            
            # Read EXIF
            original_img = Image.open(io.BytesIO(image_bytes))
            exif_data = get_exif_data(original_img)

            document.querySelector('#img-loading p').innerText = "Đang nén biểu đồ Mức Lỗi (ELA)..."
            await asyncio.sleep(0.5)

            # Perform ELA
            ela_result = calculate_ela(image_bytes)

            # Analyze Forensic Data
            analysis = analyze_forensics_data(ela_result["mean_error"], ela_result["max_error"], exif_data)
            
            prob = analysis["prob"]
            is_fake = prob > 60
            verdict_class = 'fake' if is_fake else 'real'
            verdict_icon = 'fa-triangle-exclamation' if is_fake else 'fa-check-circle'
            verdict_text = 'Phát hiện rủi ro (Nhiều dấu vết chỉnh sửa)' if is_fake else 'Hình ảnh tự nhiên, ít dấu vết can thiệp.'

            reasons_html = "".join([f"<li>{r}</li>" for r in analysis["reasons"]])
            
            img_result_content.innerHTML = f"""
                <div class="result-header">
                    <div class="verdict {verdict_class}">
                        <i class="fa-solid {verdict_icon}"></i>
                        <span>{verdict_text}</span>
                    </div>
                    <div class="confidence-score">
                        <h2>{prob}%</h2>
                        <p>Xác suất bị chỉnh sửa (Fake)</p>
                    </div>
                </div>
                
                <div class="metrics">
                    <div class="metric-item">
                        <div class="metric-header">
                            <span>Chỉ số thao túng & Chỉnh sửa (Manipulation Score)</span>
                            <span>{prob}%</span>
                        </div>
                        <div class="metric-bar-bg">
                            <div class="metric-bar-fill { 'bg-danger' if prob > 50 else 'bg-primary' }" style="width: 0%"></div>
                        </div>
                    </div>
                </div>

                <div style="display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 1.5rem;">
                    <div style="flex: 1; min-width: 300px; background: rgba(0,0,0,0.3); border-radius: 8px; padding: 1rem; border: 1px solid var(--panel-border);">
                        <h4 style="margin-bottom: 0.5rem; color: var(--accent-color); font-size: 0.95%;">Bản đồ Mức Lỗi (ELA X-Ray)</h4>
                        <img src="{ela_result['data_url']}" style="width: 100%; border-radius: 4px; box-shadow: 0 4px 6px rgba(0,0,0,0.4);" />
                        <p style="font-size: 0.8rem; color: var(--text-secondary); margin-top: 0.5rem;">Vùng có các điểm sáng chói hơn bất thường (như màu cầu vồng/trắng lốm đốm cục bộ) so với phần tối xung quanh là vùng vừa được chèn ghép thêm và chưa đồng nhất nén.</p>
                    </div>
                    
                    <div style="flex: 1; min-width: 300px; background: rgba(0,0,0,0.3); border-radius: 8px; padding: 1rem; border: 1px solid var(--panel-border);">
                        <h4 style="margin-bottom: 0.5rem; color: var(--accent-color); font-size: 0.95%;">Chi tiết điều tra (Forensics Log)</h4>
                        <ul style="font-size: 0.85rem; color: var(--text-primary); margin-left: 1.2rem; line-height: 1.6;">
                            {reasons_html}
                        </ul>
                        
                        <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px dotted var(--panel-border);">
                            <strong style="display:block; margin-bottom:0.5rem; font-size: 0.85rem; color:var(--text-secondary);">Thống kê Toán Học ELA:</strong>
                            <div style="display:flex; justify-content: space-between; font-size: 0.8rem;">
                                <span>Sai số trung bình: {ela_result['mean_error']:.2f}</span>
                                <span>Độ chệch cực đại (Max): {ela_result['max_error']:.1f}</span>
                            </div>
                        </div>
                    </div>
                </div>
            """

            img_loading.classList.add('hidden')
            img_result_content.classList.remove('hidden')

            def animate_bars(*args):
                bars = img_result_content.querySelectorAll('.metric-bar-fill')
                bars.item(0).style.width = f"{prob}%"

            window.setTimeout(create_proxy(animate_bars), 50)

        except Exception as err:
            print(err)
            window.alert(f"Lỗi khi phân tích hình ảnh: {err}")
            img_loading.classList.add('hidden')

    async def wrapper_analyze_img(e):
        import asyncio
        asyncio.ensure_future(analyze_img(e))

    proxy_analyze_img = create_proxy(wrapper_analyze_img)
    btn_analyze_img.addEventListener('click', proxy_analyze_img, False)
