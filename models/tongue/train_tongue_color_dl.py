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

BATCH_SIZE = 16  # 样本少，用小批次
EPOCHS = 50  # 早停会提前结束
LEARNING_RATE = 0.001
PATIENCE = 10  # 早停耐心值
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"使用设备: {DEVICE}")

# ================== 加载舌色标签 ==================
df = pd.read_csv(LABEL_FILE, sep='\t')
df = df[df['labels_zhi'].notna()].copy()  # 只取有舌色标签的
print(f"舌色样本总数: {len(df)}")
print("标签分布:\n", df['labels_zhi'].value_counts())

# 标签编码
label_map = {'dark': 0, 'regular': 1, 'light': 2}
df['label'] = df['labels_zhi'].map(label_map)


# ================== 自定义数据集 ==================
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
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# ================== 划分数据集 ==================
train_df, val_df = train_test_split(df, test_size=0.2, random_state=42, stratify=df['label'])
print(f"训练集: {len(train_df)}, 验证集: {len(val_df)}")

train_dataset = TongueDataset(train_df, IMAGE_DIR, transform=train_transform)
val_dataset = TongueDataset(val_df, IMAGE_DIR, transform=val_transform)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=0)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

# ================== 模型 ==================
model = models.resnet18(pretrained=True)
num_ftrs = model.fc.in_features
model.fc = nn.Linear(num_ftrs, 3)  # 3类
model = model.to(DEVICE)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=5)

# ================== 训练（带早停） ==================
best_val_acc = 0.0
best_epoch = 0
patience_counter = 0
csv_log = open("training_log_tongue_color.csv", "w", newline='')
csv_writer = csv.writer(csv_log)
csv_writer.writerow(["epoch", "train_loss", "train_acc", "val_loss", "val_acc"])

for epoch in range(EPOCHS):
    # 训练阶段
    model.train()
    train_loss = 0.0
    train_correct = 0
    train_total = 0

    for images, labels in train_loader:
        images, labels = images.to(DEVICE), labels.to(DEVICE)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        train_loss += loss.item()
        _, predicted = torch.max(outputs, 1)
        train_total += labels.size(0)
        train_correct += (predicted == labels).sum().item()

    train_acc = 100 * train_correct / train_total

    # 验证阶段
    model.eval()
    val_correct = 0
    val_total = 0
    val_loss = 0.0
    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            outputs = model(images)
            loss = criterion(outputs, labels)
            val_loss += loss.item()
            _, predicted = torch.max(outputs, 1)
            val_total += labels.size(0)
            val_correct += (predicted == labels).sum().item()

    val_acc = 100 * val_correct / val_total
    scheduler.step(val_acc)

    print(
        f"Epoch {epoch + 1}/{EPOCHS} - Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%, Val Acc: {val_acc:.2f}%")
    csv_writer.writerow([epoch + 1, f"{train_loss:.4f}", f"{train_acc:.2f}", f"{val_loss:.4f}", f"{val_acc:.2f}"])
    csv_log.flush()

    # 保存最佳模型
    if val_acc > best_val_acc:
        best_val_acc = val_acc
        best_epoch = epoch
        torch.save(model.state_dict(), "best_tongue_color_model.pth")
        print(f"  -> 保存新最佳模型，准确率: {val_acc:.2f}%")
        patience_counter = 0
    else:
        patience_counter += 1
        if patience_counter >= PATIENCE:
            print(f"早停触发，停止训练。最佳准确率: {best_val_acc:.2f}% 在第 {best_epoch + 1} 轮")
            break

# ================== 最终评估 ==================
# 加载最佳模型
model.load_state_dict(torch.load("best_tongue_color_model.pth"))
model.eval()
csv_log.close()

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

# 将数字标签转回名称
inv_label_map = {v: k for k, v in label_map.items()}
target_names = [inv_label_map[i] for i in range(3)]
report = classification_report(all_labels, all_preds, target_names=target_names)
print("\n舌色分类报告：")
print(report)
with open("classification_report_tongue_color.txt", "w", encoding="utf-8") as f:
    f.write(report)
print("分类报告已保存为 classification_report_tongue_color.txt")

# 混淆矩阵
cm = confusion_matrix(all_labels, all_preds)
np.save("confusion_matrix_tongue_color.npy", cm)
print("混淆矩阵已保存为 confusion_matrix_tongue_color.npy")
print("混淆矩阵:\n", cm)

# 每样本概率分布
prob_df = pd.DataFrame(all_probs, columns=[f"prob_{c}" for c in target_names])
prob_df['true_label'] = all_labels
prob_df['pred_label'] = all_preds
prob_df.to_csv("per_sample_probs_tongue_color.csv", index=False)
print("每样本概率分布已保存为 per_sample_probs_tongue_color.csv")

# 保存推理耗时
with open("inference_time_tongue_color.txt", "w", encoding="utf-8") as f:
    f.write(f"验证集总样本数: {len(val_loader.dataset)}\n")
    f.write(f"验证集总推理耗时: {total_inf_time * 1000:.2f} ms\n")
    f.write(f"平均每样本推理耗时: {avg_time_per_sample:.2f} ms\n")
print("推理耗时已保存为 inference_time_tongue_color.txt")

# 保存最终模型（可选）
torch.save(model.state_dict(), "final_tongue_color_model.pth")
print("舌色模型已保存为 best_tongue_color_model.pth 和 final_tongue_color_model.pth")