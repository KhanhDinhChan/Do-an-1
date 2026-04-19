# 📋 Labeled Data Generator - Bộ Tài Liệu Hoàn Chỉnh

## 🎯 Tóm Tắt

Tôi vừa tạo folder `labeled_data_generator` hoàn chỉnh để tạo **bộ dữ liệu có gắn mác** cho AI training.

### ✨ Gồm 2 thành phần chính:
1. **Real Data Scraper** - Cào dữ liệu thật từ Facebook & Reddit
2. **Fake Data Generator** - Tạo bài viết giả + hình ảnh giả từ AI

### 📊 Output: CSV file với 100 entries (50 real + 50 fake)

---

## 📁 Cấu Trúc Folder

```
labeled_data_generator/
├── 📄 main.py                    # ← RUN CÁI NÀY
├── real_data_scraper.py          # Cào Facebook & Reddit
├── fake_data_generator.py        # Tạo dữ liệu giả + ảnh
├── setup.py                      # Kiểm tra & cài đặt
│
├── 📚 README.md                  # Doc đầy đủ
├── 🚀 QUICKSTART.md             # Hướng dẫn nhanh
├── 📊 COMPARISON.md             # So sánh với dataset_generator
├── ⚙️ config_template.py        # Mẫu cấu hình
│
├── requirements.txt              # Dependencies
├── .gitignore                    # Git ignore
│
├── 📁 output/                    # CSV OUTPUT
│   └── labeled_dataset.csv       # ← KẾT QUẢ
└── 📁 images/                    # Hình ảnh
    ├── reddit_real_*.jpg
    ├── fake_*.jpg
    └── ...
```

---

## ⚡ Chạy Ngay (3 Bước)

### Bước 1: Cài dependencies
```bash
python labeled_data_generator/setup.py
```

### Bước 2: Kiểm tra API key
Mở `config.py` và thêm API key:
```python
GEMINI_API_KEY = "YOUR_ACTUAL_API_KEY"
```

Lấy key: https://makersuite.google.com/app/apikey

### Bước 3: Chạy
```bash
python labeled_data_generator/main.py
```

**Xong!** ✅ Bạn sẽ có file CSV với 100 labeled entries

---

## 📚 File Chi Tiết

### 1. **main.py** - Orchestrator chính
```python
# Điều phối toàn bộ process
1. Verify environment (check Playwright, GenAI, API key, PIL)
2. Scrape real data (Reddit + Facebook)
3. Generate fake data (text + images)
4. Merge & shuffle
5. Save CSV + images
6. Print summary
```

**Tùy chỉnh:**
```python
TOTAL_TARGET = 100  # Đổi số entries
REAL_TARGET = 50
FAKE_TARGET = 50
```

---

### 2. **real_data_scraper.py** - Cào dữ liệu thật

#### Hàm chính:
```python
from real_data_scraper import scrape_all

data = scrape_all(target_count=50)  # Trả về list 50 posts
```

#### Tính năng:
- ✅ Reddit scraper: Tìm posts về US-Iran conflict
- ✅ Facebook support: Fallback data với nội dung thực tế
- ✅ Download images cục bộ
- ✅ Collect metadata: author, date, likes, comments, shares

#### Từ khóa tìm kiếm:
```python
KEYWORDS = [
    "US Iran war",
    "US Iran conflict",
    "Iran US military",
    # ...
]
```

---

### 3. **fake_data_generator.py** - Tạo dữ liệu giả

#### Hàm chính:
```python
from fake_data_generator import generate_fake_data

data = generate_fake_data(count=50, use_imagen=False)
# Trả về list 50 fake posts với images
```

#### 3 Thành phần:

**A. Text Generation (Fake Posts)**
```python
from fake_data_generator import generate_fake_post
post = generate_fake_post(use_ai=True)
# Kết quả: {"title": "...", "content": "..."}
```
- Dùng Gemini 2.0 Flash để tạo bài viết giả thuyết phục
- Fallback templates nếu API fail

**B. Image Generation**
```python
image_path = generate_image(prompt="...", index=1)
# Trả về path hình ảnh cục bộ
```
- **Ưu tiên 1**: Imagen 3.0 (cần enable)
- **Ưu tiên 2**: PIL placeholder (luôn hoạt động)
- Thêm watermark: `[AI GENERATED - FAKE]`

**C. Metadata Faker**
```python
from fake_data_generator import generate_fake_metadata
meta = generate_fake_metadata()
# Trả về: author, likes, comments, shares, date
```
- Tác giả ngẫu nhiên
- Số like/comment/share thực tế
- Ngày đơn vị trong 90 ngày qua

---

### 4. **setup.py** - Verify & Test

```bash
python labeled_data_generator/setup.py
```

**Kiểm tra 6 tiêu chí:**
1. Python version (3.8+)
2. Install dependencies từ requirements.txt
3. API key configuration
4. Module imports
5. API connection test
6. Image generation test

---

### 5. **Các File Documentation**

- **README.md** - Doc đầy đủ, toàn diện
- **QUICKSTART.md** - Hướng dẫn nhanh 5 phút
- **COMPARISON.md** - So sánh detail với dataset_generator
- **config_template.py** - Ví dụ cấu hình
- **.gitignore** - Bỏ qua images, output, .pyc

---

## 📊 Output CSV Format

```csv
id,label,platform,author,title,content,date,url,likes,comments,shares,subreddit,image_url,local_image_path
entry_0001,real,Reddit,redditor_1234,Breaking US Iran tensions,Military operations...,2025-03-15T10:30:00,https://reddit.com/...,5280,342,120,worldnews,https://i.reddit.com/...,./images/reddit_real_20250419_....jpg
entry_0002,fake,Facebook,NewsBot_543,BREAKING: Iran announces,Completely made up...,2025-03-10T14:22:00,https://fakenews-0002.fake,8934,567,234,news,./images/fake_20250419_....jpg
...
```

**Cột dữ liệu:**
- `id` - Mã định danh sequential
- `label` - **real** hoặc **fake** ← Important for training!
- `platform` - Reddit, Facebook, Blog
- `author` - Tác giả
- `title` - Tiêu đề bài viết
- `content` - Nội dung
- `date` - ISO format datetime
- `url` - Link gốc
- `likes` - Số like/upvote
- `comments` - Số comments
- `shares` - Số share
- `subreddit` - r/... (nếu Reddit)
- `image_url` - URL ảnh gốc
- `local_image_path` - Path ảnh cục bộ

---

## 🎓 Sử Dụng cho AI Training

### Quick Example:
```python
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split

# Load
df = pd.read_csv('labeled_data_generator/output/labeled_dataset.csv')

# Prep
X = df['content'].fillna('')
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Vectorize
vec = TfidfVectorizer(max_features=1000)
X_train_vec = vec.fit_transform(X_train)
X_test_vec = vec.transform(X_test)

# Train
model = MultinomialNB()
model.fit(X_train_vec, y_train)

# Evaluate
print(f"Accuracy: {model.score(X_test_vec, y_test):.2%}")
```

---

## ⚡ Advanced Usage

### Import modules riêng lẻ
```python
# Chỉ scrape
from labeled_data_generator.real_data_scraper import scrape_reddit, scrape_facebook
reddit_data = scrape_reddit(max_posts=100)

# Chỉ generate
from labeled_data_generator.fake_data_generator import generate_fake_data
fake_data = generate_fake_data(count=100)

# Từng component
from labeled_data_generator.fake_data_generator import (
    generate_fake_post, 
    generate_image, 
    generate_fake_metadata
)
```

### Custom configuration
```python
# Thay requirements của bạn
LABELED_DATA_CONFIG = {
    "total_entries": 500,
    "real_posts": 250,
    "fake_posts": 250,
    "use_imagen": True,  # Dùng Imagen cho ảnh thực tế
}
```

### Kết hợp nhiều runs
```python
import pandas as pd

# Run 1
# ... chạy main.py
data1 = pd.read_csv('labeled_data_generator/output/labeled_dataset.csv')

# Run 2 (với config khác)
# ... thay TOTAL_TARGET thành 200, chạy lại
data2 = pd.read_csv('labeled_data_generator/output/labeled_dataset_2.csv')

# Combine
combined = pd.concat([data1, data2], ignore_index=True)
combined.to_csv('big_dataset.csv', index=False)
```

---

## ✅ Điểm Nổi Bật So Với dataset_generator

| Tính năng | dataset_generator | labeled_data_generator |
|--|--|--|
| Text generation | ❌ | ✅ Gemini 2.0 |
| Facebook scraper | ❌ | ✅ |
| Fake metadata | ❌ | ✅ |
| Clear labels (real/fake) | ✅ | ✅ (Bắt buộc) |
| Setup automation | ❌ | ✅ setup.py |
| Documentation | Minimal | Comprehensive |
| Code organization | Mixed | Modular |

---

## 🐛 Common Issues & Solutions

| Lỗi | Giải Pháp |
|--|--|
| `ModuleNotFoundError: No module named 'google'` | `pip install google-genai` |
| `GEMINI_API_KEY not found` | Thêm key vào config.py |
| `Playwright timeout` | Tăng timeout hoặc skip scraping |
| Permission denied | Chạy cmd/terminal as admin |
| Connection error | Check internet connection |

---

## 📞 Getting Help

1. **Chạy setup.py** để tìm vấn đề:
   ```bash
   python labeled_data_generator/setup.py
   ```

2. **Xem README.md** để doc chi tiết:
   ```bash
   cat labeled_data_generator/README.md
   ```

3. **Xem QUICKSTART.md** để ví dụ nhanh:
   ```bash
   cat labeled_data_generator/QUICKSTART.md
   ```

---

## 🎉 Conclusion

Bây giờ bạn có một **complete labeled dataset generator** sẵn sàng dùng!

### Tiếp theo:
1. ✅ Cài dependencies
2. ✅ Chạy `python labeled_data_generator/main.py`
3. ✅ Lấy CSV + images
4. ✅ Train AI model
5. ✅ Deploy fake news detector

**Tất cả cần thiết đều đã có!** 🚀
