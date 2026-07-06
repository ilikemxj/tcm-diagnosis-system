import os
import csv
import time
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

# ================== 配置 ==================
DATA_DIR = "C:/Users/86131/PycharmProjects/tcm_train/data/raw/TonguExpertDatabase"
LABEL_FILE = os.path.join(DATA_DIR, "Phenotypes", "L1_Labels_Manual.txt")
IMAGE_DIR = os.path.join(DATA_DIR, "TongueImage", "Raw")

BATCH_SIZE = 32
EPOCHS = 30
LR = 0.001
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"使用设备: {DEVICE}")

# ================== 加载裂纹数据 ==================
df = pd.read_csv(LABEL_FILE, sep='\t', encoding='utf-8')
df = df[df['labels_tooth_mk'].notna()].copy()
print(f"齿痕样本总数: {len(df)}")
print("标签分布:\n", df['labels_tooth_mk'].value_counts())

# 标签编码: light=0, severe=1
df['label'] = df['labels_tooth_mk'].map({'light': 0, 'severe': 1})


# ================== 数据集类 ==================
class TongueDataset(Dataset):
    def __init__(self, df, image_dir, transform=None):
        self.df = df
        self.image_dir = image_dir
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = os.path.join(self.image_dir, row['SID'] + '.jpg')
        image = Image.open(img_path).convert('RGB')
        label = row['label']
        if self.transform:
            image = self.transform(image)
        return image, label


# ================== 数据增强 ==================
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# ================== 划分数据集 ==================
train_df, val_df = train_test_split(df, test_size=0.2, random_state=42, stratify=df['label'])
print(f"训练集: {len(train_df)}, 验证集: {len(val_df)}")

train_loader = DataLoader(TongueDataset(train_df, IMAGE_DIR, train_transform), batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(TongueDataset(val_df, IMAGE_DIR, val_transform), batch_size=BATCH_SIZE, shuffle=False)

# ================== 模型 ==================
model = models.resnet18(pretrained=True)
model.fc = nn.Linear(model.fc.in_features, 2)
model = model.to(DEVICE)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=LR)

# ================== 训练 ==================
best_acc = 0.0
csv_log = open("training_log_toothmark.csv", "w", newline='')
csv_writer = csv.writer(csv_log)
csv_writer.writerow(["epoch", "train_loss", "train_acc", "val_acc"])

for epoch in range(EPOCHS):
    model.train()
    train_loss = 0.0
    correct = 0
    total = 0

    for images, labels in train_loader:
        images, labels = images.to(DEVICE), labels.to(DEVICE)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        train_loss += loss.item()
        _, preds = torch.max(outputs, 1)
        total += labels.size(0)
        correct += (preds == labels).sum().item()

    train_acc = 100 * correct / total

    # 验证
    model.eval()
    val_correct = 0
    val_total = 0
    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            outputs = model(images)
            _, preds = torch.max(outputs, 1)
            val_total += labels.size(0)
            val_correct += (preds == labels).sum().item()

    val_acc = 100 * val_correct / val_total
    print(
        f"Epoch {epoch + 1}/{EPOCHS} - Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%, Val Acc: {val_acc:.2f}%")
    csv_writer.writerow([epoch + 1, f"{train_loss:.4f}", f"{train_acc:.2f}", f"{val_acc:.2f}"])
    csv_log.flush()

    if val_acc > best_acc:
        best_acc = val_acc
        torch.save(model.state_dict(), "best_toothmark_model.pth")
        print(f"  -> 保存最佳模型，准确率: {val_acc:.2f}%")

print(f"\n训练完成！最佳验证准确率: {best_acc:.2f}%")
csv_log.close()

# ================== 最终评估 ==================
model.load_state_dict(torch.load("best_toothmark_model.pth"))
model.eval()

all_preds = []
all_labels = []
all_probs = []

with torch.no_grad():
    for images, labels in val_loader:
        images, labels = images.to(DEVICE), labels.to(DEVICE)
        outputs = model(images)
        probs = torch.softmax(outputs, dim=1)
        _, predicted = torch.max(outputs, 1)
        all_preds.extend(predicted.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())
        all_probs.extend(probs.cpu().numpy())

# 推理计时
if DEVICE.type == 'cuda':
    torch.cuda.synchronize()
start_time = time.time()
with torch.no_grad():
    for images, _ in val_loader:
        _ = model(images.to(DEVICE))
if DEVICE.type == 'cuda':
    torch.cuda.synchronize()
total_inf_time = time.time() - start_time
avg_time_per_sample = total_inf_time / len(val_loader.dataset) * 1000

print(f"\n验证集总样本数: {len(val_loader.dataset)}")
print(f"验证集总推理耗时: {total_inf_time * 1000:.2f} ms")
print(f"平均每样本推理耗时: {avg_time_per_sample:.2f} ms")

# 分类报告
target_names = ['light', 'severe']
report = classification_report(all_labels, all_preds, target_names=target_names)
print("\n齿痕分类报告：")
print(report)
with open("classification_report_toothmark.txt", "w", encoding="utf-8") as f:
    f.write(report)
print("分类报告已保存为 classification_report_toothmark.txt")

# 混淆矩阵
cm = confusion_matrix(all_labels, all_preds)
np.save("confusion_matrix_toothmark.npy", cm)
print("混淆矩阵已保存为 confusion_matrix_toothmark.npy")
print("混淆矩阵:\n", cm)

# 每样本概率分布
prob_df = pd.DataFrame(all_probs, columns=[f"prob_{c}" for c in target_names])
prob_df['true_label'] = all_labels
prob_df['pred_label'] = all_preds
prob_df.to_csv("per_sample_probs_toothmark.csv", index=False)
print("每样本概率分布已保存为 per_sample_probs_toothmark.csv")

# 保存推理耗时
with open("inference_time_toothmark.txt", "w", encoding="utf-8") as f:
    f.write(f"验证集总样本数: {len(val_loader.dataset)}\n")
    f.write(f"验证集总推理耗时: {total_inf_time * 1000:.2f} ms\n")
    f.write(f"平均每样本推理耗时: {avg_time_per_sample:.2f} ms\n")
print("推理耗时已保存为 inference_time_toothmark.txt")

torch.save(model.state_dict(), "final_toothmark_model.pth")
print("齿痕模型已保存为 best_toothmark_model.pth 和 final_toothmark_model.pth")