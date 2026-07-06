import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
import os
import csv
import time
import pandas as pd
from sklearn.metrics import f1_score
import numpy as np

# ================== 配置 ==================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"使用设备: {device}")

data_root = "C:/Users/86131/PycharmProjects/tcm_train/data/raw/shezhenv3-txt"  # 修改为你的数据集路径
batch_size = 16
num_epochs = 30
learning_rate = 1e-4
num_classes = 20


# ================== 数据集 ==================
class TongueMultiLabelDataset(Dataset):
    def __init__(self, img_dir, label_dir, transform=None):
        self.img_dir = img_dir
        self.label_dir = label_dir
        self.img_list = [f for f in os.listdir(img_dir) if f.endswith(('.jpg', '.png'))]
        self.transform = transform

    def __len__(self):
        return len(self.img_list)

    def __getitem__(self, idx):
        img_name = self.img_list[idx]
        img_path = os.path.join(self.img_dir, img_name)
        image = Image.open(img_path).convert('RGB')

        label_name = os.path.splitext(img_name)[0] + '.txt'
        label_path = os.path.join(self.label_dir, label_name)
        labels = []
        if os.path.exists(label_path):
            with open(label_path, 'r') as f:
                for line in f.readlines():
                    parts = line.strip().split()
                    if len(parts) > 0:  # 确保行不为空
                        try:
                            labels.append(int(parts[0]))
                        except:
                            pass  # 忽略无法转换的行

        # 去重并过滤有效类别
        labels = list(set([l for l in labels if 0 <= l < num_classes]))
        target = torch.zeros(num_classes)
        for l in labels:
            target[l] = 1

        if self.transform:
            image = self.transform(image)
        return image, target


# 数据增强
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ColorJitter(brightness=0.2, contrast=0.2),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

train_dataset = TongueMultiLabelDataset(
    os.path.join(data_root, "train", "images"),
    os.path.join(data_root, "train", "labels"),
    transform=train_transform
)
val_dataset = TongueMultiLabelDataset(
    os.path.join(data_root, "val", "images"),
    os.path.join(data_root, "val", "labels"),
    transform=val_transform
)

train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

print(f"训练集大小: {len(train_dataset)}")
print(f"验证集大小: {len(val_dataset)}")

# ================== 模型 ==================
model = models.resnet50(pretrained=True)
num_ftrs = model.fc.in_features
model.fc = nn.Linear(num_ftrs, num_classes)
model = model.to(device)

criterion = nn.BCEWithLogitsLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='max', patience=5)

# ================== 训练 ==================
best_f1 = 0.0
csv_log = open("training_log_multilabel.csv", "w", newline='')
csv_writer = csv.writer(csv_log)
csv_writer.writerow(["epoch", "train_loss", "val_loss", "f1_score"])

for epoch in range(num_epochs):
    model.train()
    train_loss = 0.0
    for images, targets in train_loader:
        images, targets = images.to(device), targets.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, targets)
        loss.backward()
        optimizer.step()
        train_loss += loss.item()

    # 验证
    model.eval()
    val_loss = 0.0
    all_preds = []
    all_targets = []
    with torch.no_grad():
        for images, targets in val_loader:
            images, targets = images.to(device), targets.to(device)
            outputs = model(images)
            loss = criterion(outputs, targets)
            val_loss += loss.item()
            preds = torch.sigmoid(outputs) > 0.5
            all_preds.append(preds.cpu().numpy())
            all_targets.append(targets.cpu().numpy())

    all_preds = np.concatenate(all_preds, axis=0)
    all_targets = np.concatenate(all_targets, axis=0)
    f1 = f1_score(all_targets, all_preds, average='macro')

    scheduler.step(f1)

    print(
        f"Epoch {epoch + 1}/{num_epochs} - Train Loss: {train_loss / len(train_loader):.4f}, Val Loss: {val_loss / len(val_loader):.4f}, F1 Score: {f1:.4f}")
    csv_writer.writerow([epoch + 1, f"{train_loss / len(train_loader):.4f}", f"{val_loss / len(val_loader):.4f}", f"{f1:.4f}"])
    csv_log.flush()

    if f1 > best_f1:
        best_f1 = f1
        torch.save(model.state_dict(), "best_tongue_multilabel.pth")
        print(f"  -> 保存最佳模型，F1: {f1:.4f}")

print(f"训练完成，最佳 F1: {best_f1:.4f}")
csv_log.close()

# ================== 最终评估 ==================
model.load_state_dict(torch.load("best_tongue_multilabel.pth"))
model.eval()

all_probs = []
all_preds = []
all_targets = []

with torch.no_grad():
    for images, targets in val_loader:
        images, targets = images.to(device), targets.to(device)
        outputs = model(images)
        probs = torch.sigmoid(outputs)
        preds = probs > 0.5
        all_probs.append(probs.cpu().numpy())
        all_preds.append(preds.cpu().numpy())
        all_targets.append(targets.cpu().numpy())

all_probs = np.concatenate(all_probs, axis=0)
all_preds = np.concatenate(all_preds, axis=0)
all_targets = np.concatenate(all_targets, axis=0)

# 推理计时
if device.type == 'cuda':
    torch.cuda.synchronize()
start_time = time.time()
with torch.no_grad():
    for images, _ in val_loader:
        _ = model(images.to(device))
if device.type == 'cuda':
    torch.cuda.synchronize()
total_inf_time = time.time() - start_time
avg_time_per_sample = total_inf_time / len(val_loader.dataset) * 1000

print(f"\n验证集总样本数: {len(val_loader.dataset)}")
print(f"验证集总推理耗时: {total_inf_time * 1000:.2f} ms")
print(f"平均每样本推理耗时: {avg_time_per_sample:.2f} ms")

# 每样本概率分布（20列）
label_names = [f"label_{i}" for i in range(num_classes)]
prob_df = pd.DataFrame(all_probs, columns=[f"prob_{i}" for i in range(num_classes)])
pred_df = pd.DataFrame(all_preds.astype(int), columns=[f"pred_{i}" for i in range(num_classes)])
target_df = pd.DataFrame(all_targets.astype(int), columns=[f"true_{i}" for i in range(num_classes)])
result_df = pd.concat([prob_df, pred_df, target_df], axis=1)
result_df.to_csv("per_sample_probs_multilabel.csv", index=False)
print("每样本概率分布已保存为 per_sample_probs_multilabel.csv")

# 保存推理耗时
with open("inference_time_multilabel.txt", "w", encoding="utf-8") as f:
    f.write(f"验证集总样本数: {len(val_loader.dataset)}\n")
    f.write(f"验证集总推理耗时: {total_inf_time * 1000:.2f} ms\n")
    f.write(f"平均每样本推理耗时: {avg_time_per_sample:.2f} ms\n")
print("推理耗时已保存为 inference_time_multilabel.txt")

torch.save(model.state_dict(), "final_tongue_multilabel.pth")
print("多标签模型已保存为 best_tongue_multilabel.pth 和 final_tongue_multilabel.pth")