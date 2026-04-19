"""
prepare_and_train.py
Chuẩn bị dataset từ labeled_dataset_50.csv và train model
"""
import os
import sys
import pandas as pd
import numpy as np

# Thiết lập path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "labeled_data_generator", "output", "labeled_dataset_50.csv")
PYTHON_DIR = os.path.join(BASE_DIR, "python")
TRAINING_CSV = os.path.join(PYTHON_DIR, "dataset.csv")

print("""
╔════════════════════════════════════════════════════════════╗
║        PREPARE DATASET AND TRAIN MODEL                     ║
║        Using labeled_dataset_50.csv                         ║
╚════════════════════════════════════════════════════════════╝
""")

# Step 1: Check if dataset exists
print("[1/3] Kiểm tra dataset...\n")

if not os.path.exists(DATASET_PATH):
    print(f"✗ Không tìm thấy: {DATASET_PATH}")
    print("\nHãy tạo dataset trước bằng: py labeled_data_generator/main_simple.py")
    sys.exit(1)

print(f"✓ Tìm thấy dataset: labeled_dataset_50.csv")

# Step 2: Load and prepare data
print("\n[2/3] Chuẩn bị dữ liệu cho training...\n")

try:
    df = pd.read_csv(DATASET_PATH)
    print(f"✓ Tải thành công {len(df)} rows")
    print(f"✓ Columns: {', '.join(df.columns.tolist())}")
except Exception as e:
    print(f"✗ Lỗi đọc file: {e}")
    sys.exit(1)

# Combine title + content for text field
df['text'] = (df['title'].astype(str) + " " + df['content'].astype(str)).str.strip()

# Convert label: "real" -> 0, "fake" -> 1
label_map = {"real": 0, "fake": 1}
df['label'] = df['label'].map(label_map)

# Select only needed columns
training_df = df[['text', 'label']].copy()

# Save to python folder
training_df.to_csv(TRAINING_CSV, index=False, encoding='utf-8')
print(f"\n✓ Đã tạo training dataset: {TRAINING_CSV}")
print(f"  - {len(training_df)} entries")
print(f"  - Real (0): {(training_df['label']==0).sum()}")
print(f"  - Fake (1): {(training_df['label']==1).sum()}")

# Step 3: Run training
print("\n[3/3] Khởi chạy training...\n")

os.chdir(PYTHON_DIR)
exit_code = os.system("py train.py")

if exit_code == 0:
    print("""
╔════════════════════════════════════════════════════════════╗
║              ✓ TRAINING COMPLETED!                         ║
╚════════════════════════════════════════════════════════════╝

Model files created:
  - model/vocab.json - Từ điển cho JavaScript
  - model/model.json - Model description
  - model/*.bin - Trọng số model

Ready to use in Web Application!
    """)
else:
    print("✗ Training failed with error code:", exit_code)
