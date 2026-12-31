# 中医多模态辨证辅助诊疗系统

基于 Flask + MySQL 的中医辅助诊疗系统：融合**舌象图像**（ResNet 多属性分类）、**症状文本**（BERT 特征提取）与**体检报告**（百度 OCR），结合对齐国标 GB/T 15657-2021 的**证型知识库**与**大语言模型**（DeepSeek API），实现可解释的辨证推理与报告生成。

## 功能特性

- 患者管理、多模态数据采集、辨证分析、报告生成四大模块
- 4 个舌象属性分类模型（裂纹/苔色/齿痕/舌色），独立验证集准确率 **94% / 93% / 89% / 85%**，平均单张推理 8ms
- 基于规则库的可解释辨证推理引擎（507 行，含证型鉴别要点与引用溯源）
- DeepSeek 大模型 API 集成（结构化 Prompt 多模态辨证）
- 百度 OCR 体检报告指标自动提取
- Docker Compose 一键部署（应用 + MySQL）

## 快速开始

### 方式一：Docker Compose（推荐）

```bash
cp .env.example .env   # 填入你的 DeepSeek / 百度 OCR API Key
docker-compose up --build
# 访问 http://localhost:5000
```

### 方式二：本地运行

```bash
pip install -r requirements.txt
# 1. 配置 .env（参考 .env.example：数据库、LLM_API_KEY、百度 OCR）
# 2. 初始化数据库
mysql -u demosql -p < demosql_backup.sql
python database/init_db.py
python database/seed_syndrome_data.py
# 3. 启动
python app.py
```

## 项目结构

```
app.py                  # Flask 主程序与路由注册
config.py               # 系统配置（.env 加载）
routes/                 # 路由蓝图：auth / patient / diagnosis / image
services/               # 业务服务：舌象分析、置信度、诊断服务
backend/services/       # 诊断服务（LLM 集成）
models/                 # 数据模型与 ML 模型接口
knowledge/              # 证型知识库（GB/T 15657-2021 对齐）
database/               # 建库、初始化、证型数据种子脚本
tests/                  # pytest 测试
```

## 环境变量

| 变量 | 说明 |
|---|---|
| SECRET_KEY | Flask 会话密钥 |
| DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME | MySQL 连接 |
| BAIDU_APP_ID / BAIDU_API_KEY / BAIDU_SECRET_KEY | 百度 OCR/语音 |
| LLM_API_KEY / LLM_API_URL | DeepSeek 大模型 |

## 说明

- 本项目为毕业设计演示项目，未上线；数据库中的患者数据为脚本生成的演示数据
- 模型权重（.pth）未入库，可通过训练脚本复现
- Demo 视频与评测结果：更新中

## 联系

- 邮箱：1277238223@qq.com
