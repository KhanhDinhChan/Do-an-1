# Labeled Data Generator

Công cụ tạo bộ dữ liệu có gắn mác (labeled dataset) để huấn luyện AI phát hiện tin giả.

## 📋 Cấu Trúc

```
labeled_data_generator/
├── main.py                      # Orchestrator chính
├── real_data_scraper.py        # Cào dữ liệu từ Facebook, Reddit
├── fake_data_generator.py      # Tạo dữ liệu giả với AI
├── requirements.txt            # Dependencies
├── output/                      # Thư mục output chứa CSV
└── images/                      # Hình ảnh (real + fake)
```

## 🎯 Tính Năng

### 1. **Cào Dữ Liệu Thật (Real Data Scraper)**
- ✅ Cào Reddit: Tìm bài viết liên quan US-Iran conflict
- ✅ Cào Facebook: Lấy dữ liệu từ các bài đăng công khai
- ✅ Tải hình ảnh cục bộ
- ✅ Lưu metadata: tác giả, số like, comments, shares, ngày đăng

### 2. **Tạo Dữ Liệu Giả (Fake Data Generator)**
- ✅ Tạo bài viết tin giả bằng **Google Gemini 2.0 Flash**
- ✅ Tạo hình ảnh giả bằng **Gemini Imagen 3.0** (hoặc fallback)
- ✅ Tạo metadata giả (tác giả ngẫu nhiên, likes, comments, ngày đăng)
- ✅ Đánh dấu watermark `[AI GENERATED - FAKE]` trên ảnh

### 3. **Output CSV**
CSV file với các cột:
```
id, label, platform, author, title, content, date, url, 
likes, comments, shares, subreddit, image_url, local_image_path
```

**Ví dụ:**
| id | label | platform | title | content | local_image_path |
|---|---|---|---|---|---|
| entry_0001 | real | Reddit | US Iran conflict news | ... | ./images/reddit_real_... |
| entry_0002 | fake | Facebook | Breaking news... | ... | ./images/fake_20250419... |

## 📦 Cài Đặt

### 1. Cài dependencies
```bash
cd labeled_data_generator
pip install -r requirements.txt
```

### 2. Cấu hình API key
Trong `config.py` (thư mục cha):
```python
GEMINI_API_KEY = "YOUR_API_KEY_HERE"
```

Lấy API key từ: https://makersuite.google.com/app/apikey

### 3. Install Playwright (nếu muốn scrape)
```bash
playwright install chromium
```

## 🚀 Sử Dụng

### Chạy trực tiếp
```bash
python main.py
```

### Chạy từ thư mục cha
```bash
cd ..
python labeled_data_generator/main.py
```

### Chạy các module riêng lẻ
```bash
# Chỉ cào dữ liệu thật
python real_data_scraper.py

# Chỉ tạo dữ liệu giả
python fake_data_generator.py
```

## 📊 Output

### CSV file
- **Vị trí**: `output/labeled_dataset.csv`
- **Số lượng**: 100 entries (mặc định): 50 real + 50 fake
- **Tất cả được shuffle** để tránh bias

### Hình ảnh
- **Thập chí**: `images/`
- **Real images**: `reddit_real_*.jpg`
- **Fake images**: `fake_*.jpg`

## 🔧 Tùy Chỉnh

### Thay đổi số lượng entries
Chỉnh sửa trong `main.py`:
```python
TOTAL_TARGET = 100  # Tổng số entries
REAL_TARGET = 50    # Số real posts
FAKE_TARGET = 50    # Số fake posts
```

### Sử dụng Imagen để tạo hình ảnh
```python
fake_data = run_fake_generator(FAKE_TARGET, use_imagen=True)
```

## 📝 Quy Trình Thực Hiện

```
1. Verify Environment
   ├─ Check Playwright (optional)
   ├─ Check Google GenAI SDK
   └─ Check API key & Pillow

2. Scrape Real Data
   ├─ Reddit scraper
   └─ Facebook scraper

3. Generate Fake Data
   ├─ Generate fake posts (Gemini)
   ├─ Generate fake images (Imagen/Pillow)
   └─ Generate fake metadata

4. Merge & Save
   ├─ Combine real + fake
   ├─ Shuffle data
   ├─ Assign sequential IDs
   └─ Save to CSV + Images
```

## ⚠️ Lưu Ý Quan Trọng

1. **Respect Terms of Service**: 
   - Facebook & Reddit có chính sách không cho phép scraping
   - Code này chỉ để sử dụng trong mục đích giáo dục/nghiên cứu

2. **API Rate Limiting**: 
   - Có thể gặp giới hạn request từ Gemini API
   - Code sẽ fallback sang placeholder nếu cần

3. **Dữ Liệu Giả**:
   - Dữ liệu fake được tạo bằng AI, không phải từ nguồn thực
   - Có watermark `[AI GENERATED - FAKE]` để dễ nhận biết

4. **Storage**:
   - Hình ảnh chiếm không gian lớn
   - 100 posts × ~500KB = ~50MB

## 🎓 Sử Dụng cho AI Training

```python
import pandas as pd
from sklearn.model_selection import train_test_split

# Load dataset
df = pd.read_csv('output/labeled_dataset.csv')

# Tách real/fake
real_data = df[df['label'] == 'real']
fake_data = df[df['label'] == 'fake']

# Chia train/test
X_train, X_test = train_test_split(df, test_size=0.2)

# Train model
model = YourFakeDetectionModel()
model.fit(X_train[['title', 'content']], X_train['label'])
```

## 📞 Troubleshooting

| Vấn đề | Giải pháp |
|---|---|
| API key không hợp lệ | Kiểm tra config.py, lấy key mới từ makersuite.google.com |
| Playwright timeout | Tăng timeout trong scraper.py hoặc tắt scraping |
| PIL import error | `pip install pillow` |
| No module named 'google' | `pip install google-genai` |

## 📄 License

Chỉ sử dụng cho mục đích giáo dục và nghiên cứu.
