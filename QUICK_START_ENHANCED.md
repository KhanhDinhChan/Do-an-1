# 🚀 Quick Start - Phân Tích Văn Bản (30 Giây)

## ✅ What's New (Các Tính Năng Mới)

Hệ thống phân tích văn bản đã được nâng cấp với **4 công nghệ nâng cao**:

```
Vietnamese NLP → Style Analysis → AI Detection → Consensus Check → ML Model
    ↓                ↓                 ↓              ↓              ↓
 Tokenize      Sensational      AI Probability   Fact Check    TrusScore
 Entities      Clickbait        Model ID         Sources       (0-100)
```

---

## 🎬 Getting Started (5 Bước)

### 1. Copy Vietnamese Text
```
Dán văn bản tiếng Việt vào ô input:
- Hỗ trợ đầy đủ dấu: à, á, ả, ã, ạ
- Hoặc upload file: TXT, PDF, DOCX
```

### 2. Click "Phân Tích Ngay"
```
Button nằm dưới ô input
Hệ thống sẽ xử lý trong 2-5 giây
```

### 3. See TrusScore (0-100)
```
75-100  → ✅ Uy Tín (Green)
50-74   → ⚠️  Cảnh Báo (Yellow)
0-49    → ❌ Giả Mạo (Red)
```

### 4. Review 5 Analysis Panels
```
🤖 ML Model       - Dự đoán Real/Fake
🔬 AI Detection   - Xác suất AI viết
📝 Style Analysis - Phát hiện clickbait
✓ Fact Check     - Xác minh từ nguồn
📍 Named Entities - Nhân vật, địa điểm
```

### 5. Make Decision
```
✓ Read all panels (don't just trust score)
✓ Check highlighted suspicious words
✓ Follow verification links
✓ Cross-reference with other sources
```

---

## 📊 Score Meaning

### Score Breakdown
- **95-100**: Gold Standard ⭐⭐⭐⭐⭐
- **75-94**: Trusted Source ⭐⭐⭐⭐
- **60-74**: Probably OK ⭐⭐⭐
- **45-59**: Be Careful ⭐⭐
- **0-44**: Likely Fake ⭐

---

## 🎯 What Each Panel Shows

### 1. ML Model
```json
{
  "Dự đoán": "Real | Fake",
  "Độ tự tin": "82%",
  "Real Score": "82%",
  "Fake Score": "18%"
}
```
👉 **Trained model says this is likely REAL/FAKE**

### 2. AI Detection
```
AI Probability: 35%
Likely: Human-written
Has: 2 AI-like patterns
Model: Not detected as GPT/Claude/Gemini
```
👉 **This is likely written by a HUMAN (not AI)**

### 3. Style Analysis
```
⚠️ 5 sensational words found
⚠️ CAPS abuse detected
✓ Normal punctuation
```
👉 **Clickbait detected - be skeptical**

### 4. Fact Verification
```
✓ Verified: YES
✓ From BBC, Reuters, Tuổi Trẻ
✓ Confidence: 85%
```
👉 **Claim matches trusted news sources**

### 5. Named Entities
```
LOCATION: Hà Nội, Iran, Mỹ
PERSON: Trump, Biden
ORGANIZATION: CNN, Reuters
NUMBER: 2024, 1000
```
👉 **Specific details found - higher credibility**

---

## ⚡ Examples

### Example 1 (Score: 85) ✅
```
Text: "Bộ Ngoại Giao Việt Nam phát hành tuyên bố chung..."
Result: ✅ UY TÍN
Reason: Human language, verified sources, no manipulation
```

### Example 2 (Score: 45) ⚠️
```
Text: "KINH HOÀNG!!! Tin sốc từ Iran!!!"
Result: ⚠️ CẢNH BÁO
Reason: Sensational words, caps abuse, likely fake urgency
```

### Example 3 (Score: 20) ❌
```
Text: "AI model says Iran will..."
Result: ❌ NGHI NGỜ
Reason: AI-generated (85% prob), no sources, vague
```

---

## 🔧 Setup Required

### START Flask Backend (IMPORTANT!)
```bash
python app.py
```
✅ Must run or ML model won't work!

### Optional: Google Search API
To enable fact verification:
```javascript
// In textAnalyzer.js
const GOOGLE_CSE_API_KEY = "your-key";
const GOOGLE_CUSTOM_SEARCH_ENGINE_ID = "your-engine";
```

---

## 🎓 Quick Tips

| DO ✅ | DON'T ❌ |
|------|---------|
| Read ALL 5 panels | Trust only score |
| Check highlighted words | Ignore red flags |
| Follow fact-check links | Assume AI = always fake |
| Cross-reference sources | Stop at first result |
| Consider context | Use AI-generated content |

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Flask API Error" | `python app.py` |
| "No highlighting" | Clear cache, reload |
| "Wrong language" | Use Vietnamese UTF-8 |
| "Too slow" | Check internet connection |

---

## 📊 Archive

| File | Purpose |
|------|---------|
| `vietnameseNLP.js` | Tokenization + Entity extraction |
| `styleAnalyzer.js` | Clickbait detection |
| `aiDetector.js` | AI-generated text detection |
| `consensusChecker.js` | Fact verification |
| `textAnalyzer.js` | Main integration |
| `app.py` | Backend ML model |

---

## ✨ Features at a Glance

✅ **Vietnamese NLP**: Full diacritics support  
✅ **Sensational Word Detector**: 25+ keywords  
✅ **AI Detection**: 5 different checks  
✅ **Fact Verification**: Multi-source checking  
✅ **Named Entities**: Auto-extraction  
✅ **FL Model**: 100% test accuracy  
✅ **Real-time Highlighting**: Instant visual feedback  
✅ **Mobile Friendly**: Responsive design  

---

**Ready to analyze?** → Paste text + Click "Phân Tích Ngay" → Review score + panels → Done! 🎉

For details → See `ENHANCED_ANALYSIS_GUIDE.md`
