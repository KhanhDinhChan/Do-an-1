# Quick Start Guide

Hướng dẫn nhanh để tạo bộ dữ liệu có gắn mác (labeled dataset) trong 5 phút!

## 1️⃣ Cài Đặt (2 phút)

### Bước 1: Mở terminal tại thư mục project
```bash
cd "c:\Users\Asus\Desktop\Đồ án 1"
```

### Bước 2: Cài dependencies
```bash
python labeled_data_generator/setup.py
```

Nếu có lỗi, cài manual:
```bash
pip install -r labeled_data_generator/requirements.txt
playwright install chromium
```

### Bước 3: Kiểm tra API key
Mở `config.py` và đảm bảo:
```python
GEMINI_API_KEY = "YOUR_ACTUAL_KEY_HERE"  # ← Điền API key thật
```

Không có API key? Lấy tại: https://makersuite.google.com/app/apikey

---

## 2️⃣ Chạy (3 phút)

### Cách 1: Chạy trực tiếp
```bash
python labeled_data_generator/main.py
```

### Cách 2: Kiểm tra + Chạy
```bash
cd labeled_data_generator
python setup.py        # ← Kiểm tra setup
python main.py         # ← Tạo dataset
```

### Cách 3: Import trong code Python
```python
import sys
sys.path.insert(0, 'labeled_data_generator')

from real_data_scraper import scrape_all as scrape_real
from fake_data_generator import generate_fake_data

# Scrape dữ liệu thật
real_data = scrape_real(50)
print(f"Scraped {len(real_data)} real posts")

# Generate dữ liệu giả
fake_data = generate_fake_data(50)
print(f"Generated {len(fake_data)} fake posts")
```

---

## 📊 Output

Sau khi chạy, bạn sẽ có:

### ✅ CSV file
```
labeled_data_generator/output/labeled_dataset.csv
```

**Nội dung mẫu:**
```
id,label,platform,author,title,content,date,url,likes,comments,shares,subreddit,image_url,local_image_path
entry_0001,real,Reddit,redditor_1234,US Iran tensions,Military activity...,2025-03-15,...,5280,342,120,worldnews,...,./images/reddit_real....jpg
entry_0002,fake,Facebook,NewsBot_543,Breaking news,False news...,2025-03-10,...,8934,567,234,news,./images/fake....jpg
...
```

### ✅ Hình ảnh
```
labeled_data_generator/images/
├── reddit_real_20250419....jpg   (từ Reddit)
├── reddit_real_20250419....jpg
├── fake_20250419....jpg          (AI tạo)
├── fake_20250419....jpg
└── ...
```

---

## 🎯 Sử Dụng Dataset cho AI Training

```python
import pandas as pd
from sklearn.model_selection import train_test_split

# 1. Load dataset
df = pd.read_csv('labeled_data_generator/output/labeled_dataset.csv')
print(df.head())
print(f"Total: {len(df)} posts")
print(f"Real: {(df['label']=='real').sum()}")
print(f"Fake: {(df['label']=='fake').sum()}")

# 2. Tách features
X = df[['title', 'content']]  # Features
y = df['label']               # Labels (real/fake)

# 3. Split train/test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Train model
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

vectorizer = TfidfVectorizer(max_features=1000)
X_train_vec = vectorizer.fit_transform(X_train['content'].fillna(''))
X_test_vec = vectorizer.transform(X_test['content'].fillna(''))

model = MultinomialNB()
model.fit(X_train_vec, y_train)

# 5. Evaluate
accuracy = model.score(X_test_vec, y_test)
print(f"Accuracy: {accuracy:.2%}")
```

---

## ⚙️ Tùy Chỉnh

### Thay đổi số lượng posts
Chỉnh sửa `labeled_data_generator/main.py`:
```python
TOTAL_TARGET = 100  # ← Đổi sang số muốn
REAL_TARGET = 50
FAKE_TARGET = 50
```

### Sử dụng Imagen để tạo ảnh thực tế hơn
```python
fake_data = run_fake_generator(FAKE_TARGET, use_imagen=True)  # ← True = dùng Imagen
```

### Chỉ cào dữ liệu thật hoặc tạo giả
```python
# Chỉ scrape
from real_data_scraper import scrape_all
data = scrape_all(100)

# Chỉ generate fake
from fake_data_generator import generate_fake_data
data = generate_fake_data(100)
```

---

## 🔧 Troubleshooting

| Vấn đề | Giải pháp |
|---|---|
| `ModuleNotFoundError: No module named 'google'` | Chạy: `pip install google-genai` |
| `GEMINI_API_KEY not found` | Check config.py, thêm API key |
| `Playwright timeout` | Bỏ qua scraping hoặc tăng timeout |
| `PIL cannot save image` | Chạy: `pip install pillow` |
| `No module named 'playwright'` | Chạy: `pip install playwright` + `playwright install` |

---

## 📁 File Structure

```
labeled_data_generator/
├── main.py                 ← Chạy cái này để tạo dataset
├── real_data_scraper.py    ← Cào dữ liệu từ Reddit/Facebook
├── fake_data_generator.py  ← Tạo tin giả từ AI
├── setup.py               ← Kiểm tra setup
├── requirements.txt       ← Dependencies
├── README.md              ← Doc đầy đủ
├── COMPARISON.md          ← So sánh với dataset_generator
├── QUICKSTART.md          ← Đây (hướng dẫn nhanh)
├── output/
│   └── labeled_dataset.csv  ← 📊 CSV OUTPUT
└── images/
    ├── reddit_real_*.jpg
    ├── fake_*.jpg
    └── ...
```

---

## 📈 Expected Output

Sau ~2-5 phút (tùy tốc độ internet), bạn sẽ thấy:

```
╔════════════════════════════════════════════════════════════╗
║     LABELED DATA GENERATOR FOR AI TRAINING                 ║
║     US-Iran Conflict Dataset                                ║
║     Real + Fake posts with full metadata                    ║
╚════════════════════════════════════════════════════════════╝

[1/4] Verifying environment...
  ✓ Playwright installed
  ✓ Google GenAI SDK installed
  ✓ Gemini API key configured
  ✓ PIL (Pillow) installed
  All critical dependencies OK!

[2/4] Scraping REAL data from social media...
  [REDDIT] Scraping posts...
    Searching: 'US Iran war'
    ✓ Post: US Iran Military Tensions Rise...
    ...
  ✓ Scraped 30 real posts

[3/4] Generating FAKE data with AI...
  [1/50] Generating fake post...
    ✓ Imagen image: fake_20250419...jpg
  ...
  ✓ Generated 50 fake posts

[4/4] Merging and saving to CSV...
  ✓ Saved to labeled_dataset.csv

╔════════════════════════════════════════════════════════════╗
║               DATASET GENERATION COMPLETE!                 ║
╠════════════════════════════════════════════════════════════╣
║  Total entries:              100                            ║
║  Real posts (labeled):        50 ( 50%)                    ║
║  Fake posts (labeled):        50 ( 50%)                    ║
║                                                              ║
║  CSV file: labeled_dataset.csv                             ║
║  Images folder: labeled_data_generator/images/             ║
╚════════════════════════════════════════════════════════════╝

✓ Dataset ready for AI training!
```

---

## 🎓 Tiếp Theo

Sau khi có dataset:

1. ✅ **Phân tích dữ liệu** - Dùng pandas để khám phá data
2. ✅ **Xây dựng model** - Dùng scikit-learn, TensorFlow, PyTorch
3. ✅ **Validation** - Test trên real-world fake news
4. ✅ **Deploy** - Integrate vào web app hoặc chatbot

---

## 💡 Tips

- 📌 **Lưu dataset**: Copy folder `output/` và `images/` để backup
- 📌 **Scale up**: Chỉnh `TOTAL_TARGET` thành 1000+ cho dataset lớn hơn
- 📌 **Customization**: Edit prompts trong `fake_data_generator.py` để thay đổi nội dung
- 📌 **Rate limiting**: Thêm `time.sleep()` nếu API throttle

---

## 👥 Support

Nếu gặp vấn đề:
1. Kiểm tra lại `config.py` có API key không
2. Chạy `setup.py` để kiểm tra dependencies
3. Xem `README.md` để hiểu thêm chi tiết
4. Xem `COMPARISON.md` để so sánh với `dataset_generator`

**Happy dataset generation!** 🎉
