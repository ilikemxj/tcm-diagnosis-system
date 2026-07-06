import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

# ================== 配置 ==================
MODELS = {
    'tongue_color': {
        'title': '舌色分类', 'file_prefix': 'tongue_color',
        'classes': ['dark', 'regular', 'light'], 'npy': 'confusion_matrix_tongue_color.npy',
        'csv': 'training_log_tongue_color.csv'
    },
    'tongue_coating': {
        'title': '苔色分类', 'file_prefix': 'tongue_coating',
        'classes': ['light_yellow', 'white', 'yellow'], 'npy': 'confusion_matrix_tongue_coating.npy',
        'csv': 'training_log_tongue_coating.csv'
    },
    'fissure': {
        'title': '裂纹分类', 'file_prefix': 'fissure',
        'classes': ['light', 'severe'], 'npy': 'confusion_matrix_fissure.npy',
        'csv': 'training_log_fissure.csv'
    },
    'toothmark': {
        'title': '齿痕分类', 'file_prefix': 'toothmark',
        'classes': ['light', 'severe'], 'npy': 'confusion_matrix_toothmark.npy',
        'csv': 'training_log_toothmark.csv'
    },
}

MULTILABEL_CSV = 'training_log_multilabel.csv'
MULTILABEL_TITLE = '多标签分类'


# ================== 图5-2：训练曲线 ==================
def plot_training_curves():
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    axes_flat = axes.flatten()

    idx = 0
    for key, cfg in MODELS.items():
        csv_path = cfg['csv']
        if not os.path.exists(csv_path):
            print(f"跳过 {cfg['title']}：找不到 {csv_path}")
            continue
        df = pd.read_csv(csv_path)
        epochs = df['epoch']

        ax1 = axes_flat[idx]
        ax2 = ax1.twinx()
        l1 = ax1.plot(epochs, df['train_acc'], 'b-', label='Train Acc', linewidth=1.5)
        l2 = ax1.plot(epochs, df['val_acc'], 'r-', label='Val Acc', linewidth=1.5)
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy (%)')
        ax1.set_title(f'{cfg["title"]} - Acc', fontsize=11)
        ax1.legend(loc='upper left')

        if 'val_loss' in df.columns:
            l3 = ax2.plot(epochs, df['val_loss'], 'g--', label='Val Loss', linewidth=1.5)
            ax2.set_ylabel('Loss')
            ax2.legend(loc='upper right')

        idx += 1

    ax = axes_flat[idx]
    if os.path.exists(MULTILABEL_CSV):
        df = pd.read_csv(MULTILABEL_CSV)
        epochs = df['epoch']
        ax.plot(epochs, df['f1_score'], 'm-', label='F1 Score', linewidth=1.5)
        ax.set_xlabel('Epoch')
        ax.set_ylabel('F1 Score')
        ax.set_title(f'{MULTILABEL_TITLE} - F1', fontsize=11)
        ax.legend(loc='lower right')
        ax2 = ax.twinx()
        if 'val_loss' in df.columns:
            ax2.plot(epochs, df['val_loss'], 'g--', label='Val Loss', linewidth=1.5)
            ax2.set_ylabel('Loss')
            ax2.legend(loc='upper right')

    for i in range(idx + 1, len(axes_flat)):
        axes_flat[i].axis('off')

    plt.tight_layout()
    plt.savefig('图5-2_训练曲线.png', bbox_inches='tight')
    plt.close()
    print("训练曲线已保存为 图5-2_训练曲线.png")


# ================== 图5-1：混淆矩阵 ==================
def plot_confusion_matrices():
    npy_files = {k: v for k, v in {
        '舌色分类': 'confusion_matrix_tongue_color.npy',
        '苔色分类': 'confusion_matrix_tongue_coating.npy',
        '裂纹分类': 'confusion_matrix_fissure.npy',
        '齿痕分类': 'confusion_matrix_toothmark.npy',
    }.items() if os.path.exists(v)}

    n = len(npy_files)
    cols = min(2, n) if n > 0 else 1
    rows = (n + cols - 1) // cols if n > 0 else 1
    fig, axes = plt.subplots(rows, cols, figsize=(5 * cols, 4 * rows))
    if n == 1:
        axes = [axes]
    elif n > 1:
        axes = axes.flatten()

    for idx, (title, npy_path) in enumerate(npy_files.items()):
        cm = np.load(npy_path)
        # 找对应的类别名
        classes = None
        for key, cfg in MODELS.items():
            if cfg['npy'] == npy_path:
                classes = cfg['classes']
                break
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[idx],
                    xticklabels=classes, yticklabels=classes)
        axes[idx].set_title(title, fontsize=12, fontweight='bold')
        axes[idx].set_xlabel('Predicted')
        axes[idx].set_ylabel('True')

    for i in range(idx + 1, len(axes) if hasattr(axes, '__len__') else 1):
        if i < len(axes):
            axes[i].axis('off')

    plt.tight_layout()
    plt.savefig('图5-1_混淆矩阵.png', bbox_inches='tight')
    plt.close()
    print("混淆矩阵已保存为 图5-1_混淆矩阵.png")


# ================== 汇总表格 ==================
def print_summary_table():
    print("\n" + "=" * 80)
    print("模型性能汇总表（供论文 Table 5-3 使用）")
    print("=" * 80)
    print(f"{'模型':<12} {'准确率/F1':<12} {'样本数':<8} {'推理耗时(ms)':<12}")
    print("-" * 80)

    for key, cfg in MODELS.items():
        csv_path = cfg['csv']
        txt_path = f"inference_time_{cfg['file_prefix']}.txt"
        best_acc = 'N/A'
        n_samples = 'N/A'
        inf_time = 'N/A'

        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            best_acc = f"{df['val_acc'].max():.2f}%"
            n_samples = '—'

        if os.path.exists(txt_path):
            with open(txt_path, 'r') as f:
                for line in f:
                    if '平均每样本' in line:
                        inf_time = line.split(':')[-1].strip()
                    elif '总样本数' in line:
                        n_samples = line.split(':')[-1].strip()

        print(f"{cfg['title']:<12} {best_acc:<12} {n_samples:<8} {inf_time:<12}")

    # 多标签
    csv_path = MULTILABEL_CSV
    txt_path = 'inference_time_multilabel.txt'
    best_f1 = 'N/A'
    n_samples = 'N/A'
    inf_time = 'N/A'
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        best_f1 = f"{df['f1_score'].max():.4f}"
    if os.path.exists(txt_path):
        with open(txt_path, 'r') as f:
            for line in f:
                if '平均每样本' in line:
                    inf_time = line.split(':')[-1].strip()
                elif '总样本数' in line:
                    n_samples = line.split(':')[-1].strip()
    print(f"{'多标签(F1)':<12} {best_f1:<12} {n_samples:<8} {inf_time:<12}")

    print("=" * 80)


if __name__ == '__main__':
    print("正在生成训练曲线...")
    plot_training_curves()
    print("正在生成混淆矩阵...")
    plot_confusion_matrices()
    print_summary_table()
    print("\n所有图表生成完成！")
