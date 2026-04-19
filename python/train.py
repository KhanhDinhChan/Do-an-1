import os
import io
import json
import numpy as np
import pandas as pd
import subprocess
import tensorflow as tf
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, GlobalAveragePooling1D, Dense, Dropout
import sys
import numpy as np

np.object = object
np.bool = bool
np.complex = complex
import tensorflowjs as tfjs

# Khắc phục lỗi in Tiếng Việt trên Terminal Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8')

# ================================
# CONFIGURATIONS
# ================================
CSV_PATH = "dataset.csv"
MODEL_EXPORT_DIR = os.path.join("..", "model")
H5_TMP_PATH = "temp_model.h5"

VOCAB_SIZE = 10000
MAX_LENGTH = 100
EMBEDDING_DIM = 32
TRUNC_TYPE = 'post'
PADDING_TYPE = 'post'
OOV_TOK = "<OOV>"

# Tạo thư mục xuất nếu chưa có
os.makedirs(MODEL_EXPORT_DIR, exist_ok=True)

# ================================
# 1. TẢI VÀ CHUẨN BỊ DỮ LIỆU
# ================================
try:
    df = pd.read_csv(CSV_PATH)
except FileNotFoundError:
    print(f"[!] Không tìm thấy {CSV_PATH}. Vui lòng tạo tệp này (có cốt text và label).")
    exit()

sentences = df['text'].astype(str).tolist()
labels = df['label'].astype(int).tolist()

print(f"[*] Đã tải {len(sentences)} mẫu dữ liệu.")

# ================================
# 2. XÂY DỰNG TỪ ĐIỂN (TOKENIZER)
# ================================
tokenizer = Tokenizer(num_words=VOCAB_SIZE, oov_token=OOV_TOK)
tokenizer.fit_on_texts(sentences)
word_index = tokenizer.word_index

# Convert to sequences & pad
sequences = tokenizer.texts_to_sequences(sentences)
padded = pad_sequences(sequences, maxlen=MAX_LENGTH, padding=PADDING_TYPE, truncating=TRUNC_TYPE)

# Convert labels to numpy array
training_labels = np.array(labels)

print("[*] Đã cấu trúc mảng từ vựng và đệm dữ liệu thành công.")

# Lưu lại Từ điển sang json để JavaScript có thể đọc và dịch giống Python
vocab_json_path = os.path.join(MODEL_EXPORT_DIR, "vocab.json")
with open(vocab_json_path, 'w', encoding='utf-8') as f:
    json.dump(word_index, f, ensure_ascii=False)
print(f"[*] Đã xuất Từ Điển cho Web: {vocab_json_path}")

# ================================
# 3. KHỞI TẠO MÔ HÌNH (MODEL)
# ================================
model = Sequential([
    Embedding(VOCAB_SIZE, EMBEDDING_DIM, input_length=MAX_LENGTH),
    GlobalAveragePooling1D(),
    Dense(24, activation='relu'),
    Dropout(0.2),
    Dense(1, activation='sigmoid') # Output: 0-1 (Sigmoid for binary classification)
])

model.compile(loss='binary_crossentropy', optimizer='adam', metrics=['accuracy'])
model.summary()

# ================================
# 4. TIẾN HÀNH HUẤN LUYỆN
# ================================
print("\n[*] Đang đào tạo Mô hình Học Sâu...")
num_epochs = 20
history = model.fit(padded, training_labels, epochs=num_epochs, verbose=1)

# ================================
# 5. XUẤT MÔ HÌNH SANG JAVASCRIPT (TFJS)
# ================================
print("\n[*] Gọi tensorflowjs để lưu trực tiếp mô hình...")
try:
    tfjs.converters.save_keras_model(model, MODEL_EXPORT_DIR)
    print(f"\n[+] HOÀN TẤT! Mô hình gốc (.json và .bin) đã được đặt tại: {MODEL_EXPORT_DIR}")
    print("[+] Trình duyệt (file Javascript) đã có thể giao tiếp với AI này.")
except Exception as e:
    print(f"[!] Lỗi khi xuất bằng tensorflowjs: {e}")

