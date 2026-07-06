# TCM Multi-modal Diagnosis System

## Overview
Traditional Chinese Medicine (TCM) multi-modal diagnosis assistant system.
Built with Flask, using PyTorch models for tongue diagnosis and Baidu AI APIs for OCR/Speech.

## Tech Stack
- **OS**: Ubuntu 22.04 LTS
- **Python**: 3.10.12
- **Framework**: Flask 2.3.3 + Flask-CORS 4.0.0
- **Database**: MySQL 8.0 (BaoTa panel)
- **ML**: PyTorch (torch >= 1.13.0), torchvision, transformers
- **AI APIs**: Baidu AIP (OCR, Speech), LLM API
- **Web Server**: Nginx (BaoTa panel)
- **Python WSGI**: Flask dev server / gunicorn

## Database Config
- Host: localhost
- Port: 3306
- User: demosql
- Password: (see .env)
- Database: demosql

### Database Tables (16 total)
- users, patients, medical_records
- symptoms, symptom_detection_results
- syndrome_types, syndrome_symptom_rules, syndrome_diagnosis_results
- system_diagnosis, system_evaluation, system_logs
- image_features, text_features, multimodal_data
- face_diagnosis_labels, doctor_feedback

## Project Structure
```
project1/
  app.py              # Main Flask application
  config.py           # System configuration
  .env                # Environment variables (gitignored)
  .env.example        # Environment template
  requirements.txt    # Python dependencies
  database/           # Database connection and init scripts
    db_connection.py
    init_db.py
    seed_syndrome_data.py
  models/             # Data models + ML model files
    diagnosis.py
    medical_record.py
    patient.py
    user.py
    tongue/           # Tongue diagnosis ML models (5 .pth files, ~263MB)
  routes/             # Flask route blueprints
    auth_routes.py
    patient_routes.py
    diagnosis_routes.py
    image_routes.py
  services/           # Business logic services
    tongue_service.py
    diagnosis_service.py
    confidence_service.py
    text_service.py
    image_service.py
  backend/services/   # Additional diagnosis services
    diagnosis_service.py
  knowledge/          # TCM knowledge base
    knowledge_base.py
  utils/              # Helper utilities
    helpers.py
    validators.py
  static/             # Static files
    css/
    js/
    uploads/images/   # Uploaded tongue/face images (gitignored)
  templates/          # HTML templates
  tests/              # Test files
    test_diagnosis.py
    test_patient.py
```

## ML Models
The `models/tongue/` directory contains 5 trained PyTorch models:
- `best_tongue_multilabel.pth` (~91MB) - Multi-label tongue classification
- `best_fissure_model.pth` (~43MB) - Tongue fissure detection
- `best_tongue_coating_model.pth` (~43MB) - Tongue coating color
- `best_tongue_color_model.pth` (~43MB) - Tongue body color
- `best_toothmark_model.pth` (~43MB) - Toothmark detection

These model files are NOT included in the git repo (see .gitignore).
They are backed up separately in the backup archive.

## Setup Instructions

### 1. Clone the repo
```bash
git clone <repo-url> project1
cd project1
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env with your database credentials and API keys
```

### 5. Setup MySQL
```bash
mysql -u root -p
```
```sql
CREATE DATABASE demosql CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'demosql'@'localhost' IDENTIFIED BY 'your-password';
GRANT ALL PRIVILEGES ON demosql.* TO 'demosql'@'localhost';
FLUSH PRIVILEGES;
```

### 6. Import database
```bash
mysql -u demosql -p demosql < demosql_backup.sql
```

### 7. Restore model files
Copy the `.pth` files from the backup archive to `models/tongue/`.

### 8. Run the application
```bash
python app.py
```
The app will be available at http://localhost:5000

## Docker Setup (Alternative)
```bash
docker-compose up --build
```

## Notes
- API keys (Baidu AI, LLM) should be stored in .env, not hardcoded
- Model files (.pth) are excluded from git due to size
- Uploaded images in static/uploads/ are excluded from git
