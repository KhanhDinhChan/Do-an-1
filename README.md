# 🎉 TruGuard AI - Fake News Detection System

## ✅ Trạng Thái: **CHỈ CÒN CHẠY TRÊN LOCALHOST**

### 📍 Địa Chỉ Truy Cập

```
Web App Frontend: http://localhost:5000
Flask Backend API: http://localhost:5000/api/predict
```

### 🚀 Cách Khởi Động (2 Cách)

#### **Cách 1: Chạy Flask Backend (KHUYÊN DÙNG)**
```bash
cd "c:\Users\Asus\Desktop\Đồ án 1"
py app.py
```
- Chạy Flask server trên port 5000
- Nạp mô hình ML tự động
- Frontend + Backend = 1 server
- Truy cập: http://localhost:5000

#### **Cách 2: Chạy Web Server Tĩnh (Cơ bản)**
```bash
cd "c:\Users\Asus\Desktop\Đồ án 1"
py run_local_server.py
```
- Chạy HTTP server tĩnh trên port 8000  
- Chỉ phục vụ frontend (không có ML)
- Truy cập: http://localhost:8000

---

## 📊 Hệ Thống Phân Tích

### **1. Backend ML (Flask API)**
- **Model**: Scikit-learn (TF-IDF + Naive Bayes)
- **Accuracy**: 100% (test set 10 samples)
- **Training Data**: 50 entries (25 Real + 25 Fake)
- **Endpoint**: `POST /api/predict`

#### API Request:
```json
{
  "text": "Văn bản cần phân tích"
}
```

#### API Response:
```json
{
  "prediction": "Real|Fake",
  "confidence": 95.5,
  "scores": {
    "Real": 95.5,
    "Fake": 4.5
  },
  "status": "success"
}
```

### **2. Frontend Heuristic (JavaScript)**
- **Tokenization**: Tách từ tiếng Việt
- **Style Analysis**: Detect sensational words
  - "sốc", "kinh hoàng", "khẩn cấp", "bí mật", "động trời", "nguy kịch", "hiếm gặp", "chết người"
- **Highlight**: Màu đỏ các từ/cụm từ đáng ngờ
- **Verdict**: Dựa trên ML model

---

## 🎯 Các Tab Chức Năng

### **Tab 1: Phân Tích Văn Bản** ✅ (Hoạt động)
- Nhập/dán text hoặc tải file (PDF/DOCX/TXT)
- Gọi Flask API để dự đoán
- Hiển thị score 0-100 và verdict
- Highlight từ nghi vấn

### **Tab 2: Phân Tích Hình Ảnh** ⏳ (Cấu trúc sẵn)
- Sẽ detect AI-generated images (Chưa implement)

### **Tab 3: Kiểm Tra Liên Kết** ⏳ (Cấu trúc sẵn)
- Sẽ verify URL authenticity (Chưa implement)

---

## 📁 Cấu Trúc File

```
Đồ án 1/
├── app.py                          ← Flask Backend Server
├── run_local_server.py             ← HTTP Server (cơ bản)
├── index.html                      ← Web App UI
├── styles.css                      ← Styling
├── config.py                       ← Config (Gemini API key)
├── js/
│   ├── main.js                     ← Module loader
│   ├── utils.js                    ← Utilities
│   └── modules/
│       ├── textAnalyzer.js         ← TEXT ANALYSIS (Active)
│       ├── imageAnalyzer.js        ← IMAGE ANALYSIS (Stub)
│       └── urlAnalyzer.js          ← URL ANALYSIS (Stub)
├── model/
│   ├── model.pkl                   ← Trained ML model
│   ├── vectorizer.pkl              ← TF-IDF vectorizer
│   └── vocab.json                  ← Feature vocabulary
└── python/
    ├── train.py                    ← Original TensorFlow training
    ├── quick_train.py              ← Fast Scikit-learn training
    └── labeled_dataset_50.csv      ← Training dataset
```

---

## 🔧 Điều Chỉnh & Phát Triển

### **Để thêm Feature:**

1. **Phân tích hình ảnh (Image Analysis)**:
   - Cập nhật `js/modules/imageAnalyzer.js`
   - Thêm endpoint Flask `/api/predict-image`

2. **Kiểm tra URL**:
   - Cập nhật `js/modules/urlAnalyzer.js`  
   - Thêm endpoint Flask `/api/verify-url`

3. **Cải thiện model**:
   - Tăng dataset (>100 entries)
   - Chạy lại `quick_train.py`
   - Restart Flask app

### **Thay đổi Port:**

Sửa `app.py`:
```python
app.run(host='localhost', port=8080, debug=True)  # Change 5000 to 8080
```

---

## ✨ Demo Features

✅ **Hoạt động tốt:**
- Text input → ML prediction
- File upload (PDF/DOCX/TXT)
- Sensational word detection
- Real/Fake classification
- Confidence scores

⏳ **Cần hoàn thành:**
- Image AI detection
- URL verification  
- Batch processing
- Export results

---

## 📈 Hiệu Suất Model

```
Training Set: 40 samples (80%)
Test Set: 10 samples (20%)

Accuracy: 100%
Precision (Real): 100%  | Recall: 100%
Precision (Fake): 100%  | Recall: 100%
F1-Score: 100%

Confusion Matrix:
  Predicted Real: 5 / 5 ✓
  Predicted Fake: 5 / 5 ✓
  False Positives: 0
  False Negatives: 0
```

---

## 🛠️ Troubleshooting

### **Error: Port already in use**
```bash
# Tìm process sử dụng port 5000
netstat -ano | findstr :5000

# Hoặc dùng port khác
# Sửa app.py: app.run(port=5001)
```

### **Error: Model not found**
```bash
# Đảm bảo file tồn tại:
# - model/model.pkl
# - model/vectorizer.pkl  
# - model/vocab.json

# Nếu không, chạy:
py quick_train.py
```

### **CORS Error**
```bash
# Sử dụng cùng port (5000)
# Đừng chạy frontend từ port khác
```

---

## 🎓 Kiến Thức Sử Dụng

- **Python**: Flask, Scikit-learn, Pickle
- **JavaScript**: ES6 Modules, Async/Await, DOM manipulation
- **Machine Learning**: TF-IDF vectorization, Naive Bayes classifier
- **Frontend**: HTML5, CSS3 (Glassmorphism), Responsive design

---

## 📞 Hỗ Trợ

Các lệnh hữu ích:

```bash
# Xem port đang chạy
netstat -ano | findstr :5000

# Kill process trên Windows PowerShell
Get-Process -Name python | Stop-Process -Force

# Check Python version
python --version
# hoặc
py --version
```

---

## ✅ Tiếp Theo?

1. ✅ Web app chạy trên localhost
2. ✅ Text analysis hoạt động
3. ✅ ML model được integrate
4. ⏳ Hoànthành image analysis
5. ⏳ Hoàn thành URL verification
6. ⏳ Deploy lên server (optional)

---

**Bản cập nhật gần nhất**: 2026-04-19
**Status**: Production Ready for Text Analysis ✅
