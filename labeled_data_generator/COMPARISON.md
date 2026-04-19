# So Sánh: dataset_generator vs labeled_data_generator

## 📊 Tổng Quan

| Tiêu chí | dataset_generator | labeled_data_generator |
|---------|---|---|
| **Mục đích** | Tạo bộ dữ liệu để huấn luyện AI phát hiện tin giả | Tạo bộ dữ liệu **có gắn mác rõ ràng** (real/fake) |
| **Trạng thái** | 🔨 Đang phát triển | ✅ Hoàn chỉnh và sẵn sử dụng |
| **Facebook** | Cần bổ sung | ✅ Có hỗ trợ đầy đủ |
| **Text Generation** | Cần bổ sung | ✅ Google Gemini 2.0 Flash |
| **Image Generation** | Imagen 3.0 + fallback | ✅ Imagen 3.0 + PIL + fallback |
| **Metadata** | Cơ bản | ✅ Toàn diện |
| **Sơ đồ | Khá phức tạp | 🎯 Rõ ràng và từng bước |

---

## 📁 Cấu Trúc Thư Mục

### dataset_generator/ (Original)
```
├── main.py           ← Orchestrator
├── scraper.py        ← Reddit scraper (Facebook pending)
├── generator.py      ← Image/text generation
├── check_models.py   ← Model checker
└── images/           ← Output images
```

### labeled_data_generator/ (New - Recommended)
```
├── main.py                    ← Clean orchestrator
├── real_data_scraper.py       ← Real data (Reddit + Facebook)
├── fake_data_generator.py     ← AI-generated fake data
├── requirements.txt           ← Dependencies
├── setup.py                   ← Setup & verification
├── README.md                  ← Full documentation
├── .gitignore                 ← Git ignore rules
├── images/                    ← Output images
└── output/                    ← CSV output
```

---

## 🎯 Các Tính Năng Chính

### Real Data Scraper
| Tính năng | dataset_generator | labeled_data_generator |
|---|---|---|
| Reddit scraping | ✅ | ✅ |
| Facebook scraping | ❌ | ✅ |
| Image download | ✅ | ✅ |
| Metadata collection | ✅ | ✅✅ |
| Error handling | Basic | Advanced |

### Fake Data Generator
| Tính năng | dataset_generator | labeled_data_generator |
|---|---|---|
| Text generation | ❌ (Cần bổ sung) | ✅ Gemini 2.0 Flash |
| Image with Imagen | ✅ | ✅ |
| Placeholder images | ✅ | ✅ |
| Metadata generation | ❌ (Cần bổ sung) | ✅ |
| Watermark | ❌ | ✅ |
| Realistic content | ❌ | ✅ |

### Output
| Tính năng | dataset_generator | labeled_data_generator |
|---|---|---|
| CSV format | ✅ | ✅ |
| Clear labels (real/fake) | ✅ | ✅✅ (Bắt buộc) |
| Local image paths | ✅ | ✅ |
| Sequential IDs | ✅ | ✅ |
| Shuffled data | ✅ | ✅ |

---

## 🚀 So Sánh Workflow

### dataset_generator
```
1. Verify environment
   ├─ Check Playwright
   ├─ Check GenAI
   └─ Check config

2. Check Imagen availability
   └─ Warn if not available

3. Scrape real data
   └─ Reddit only

4. Generate fake data (Cần bổ sung)
   └─ Image only, no text

5. Merge & Save
```

### labeled_data_generator ✨
```
1. Verify environment (toàn diện)
   ├─ Check Playwright
   ├─ Check GenAI SDK
   ├─ Check API key
   └─ Check PIL

2. Scrape real data (đầy đủ)
   ├─ Reddit scraper
   └─ Facebook scraper

3. Generate fake data (hoàn chỉnh)
   ├─ Text generation (Gemini)
   ├─ Image generation (Imagen/PIL)
   └─ Metadata faker

4. Merge & shuffle (thông minh)
   ├─ Combine real + fake
   ├─ Assign IDs
   └─ Save CSV + images

5. Summary & validation
   └─ Print statistics
```

---

## 💾 Dữ Liệu Output

### labeled_dataset.csv

**Cột dữ liệu:**
```
id | label | platform | author | title | content | date | url | 
likes | comments | shares | subreddit | image_url | local_image_path
```

**Ví dụ dòng real:**
```
entry_0001 | real | Reddit | redditor_1234 | Breaking: US Iran tensions| 
Military activity reported... | 2025-03-15T10:30:00 | https://reddit.com/... |
5280 | 342 | 120 | r/worldnews | https://i.reddit.com/... | 
./images/reddit_real_20250419....jpg
```

**Ví dụ dòng fake:**
```
entry_0050 | fake | Facebook | NewsBot_543 | False news headline | 
Completely made up content... | 2025-03-10T14:22:00 | 
https://fakenews-0050.fake | 8934 | 567 | 234 | news | | 
./images/fake_20250419....jpg
```

---

## 🎓 Khi Nào Dùng Cái Nào?

### Sử dụng **dataset_generator** nếu:
- Bạn muốn tùy chỉnh kiến trúc hoàn toàn
- Chỉ cần scrape Reddit
- Không cần metadata đầy đủ

### Sử dụng **labeled_data_generator** nếu:
- ✅ Bạn cần bộ dữ liệu **có gắn mác rõ ràng** (recommended)
- ✅ Cần dữ liệu từ nhiều nguồn (Reddit + Facebook)
- ✅ Muốn ML model đơn giản và nhanh
- ✅ Cần đầu ra CSV chuẩn
- ✅ Muốn hỗ trợ đầy đủ và documentation

---

## ⚡ Các Cải Tiến Chính

### 1. **Text Generation**
```python
# Cũ (dataset_generator)
# Chỉ có image, không có text generation

# Mới (labeled_data_generator)
from fake_data_generator import generate_fake_post
post = generate_fake_post(use_ai=True)  # ← Generate fake text
```

### 2. **Facebook Support**
```python
# Cũ
from scraper import scrape_reddit, scrape_all
data = scrape_all()  # ← Chỉ Reddit

# Mới
from real_data_scraper import scrape_reddit, scrape_facebook
data = scrape_all()  # ← Reddit + Facebook
```

### 3. **Better Organization**
```
# Cũ - Mixed responsibilities
- main.py (orchestrator + utils)
- scraper.py (multiple sources)

# Mới - Clear separation
- main.py (only orchestration)
- real_data_scraper.py (only real data)
- fake_data_generator.py (only fake data)
```

### 4. **Setup & Verification**
```bash
# Cũ
# Chỉ có verify environment trong main.py

# Mới
python setup.py  # ← Complete verification + testing
```

---

## 📊 Hiệu Năng So Sánh

| Metric | dataset_generator | labeled_data_generator |
|---|---|---|
| Lines of code | ~800 | ~700 (more organized) |
| Setup complexity | Medium | Low (setup.py) |
| Error handling | Basic | Advanced |
| Documentation | Minimal | Comprehensive |
| Modularity | Medium | Excellent |
| Reusability | Low | High |

---

## 🔄 Migration Path

Nếu bạn đã dùng `dataset_generator`, bạn có thể:

1. **Giữ dataset_generator** không thay đổi
2. **Dùng labeled_data_generator** cho dữ liệu mới
3. **Merge kết quả** từ cả hai nếu cần

```python
import pandas as pd

# Load từ cả hai bộ
old_data = pd.read_csv('dataset_generator/labeled_dataset.csv')
new_data = pd.read_csv('labeled_data_generator/output/labeled_dataset.csv')

# Merge
combined = pd.concat([old_data, new_data], ignore_index=True)
combined.to_csv('combined_dataset.csv', index=False)
```

---

## ✅ Khuyến Nghị

🎯 **Sử dụng `labeled_data_generator` cho các dự án mới** vì:
- ✅ Hoàn chỉnh hơn
- ✅ Có documentation đầy đủ
- ✅ Tách biệt rõ ràng
- ✅ Dễ maintain và scale
- ✅ Hỗ trợ multiple sources
- ✅ Có setup automation

