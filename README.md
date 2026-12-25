# Weapon Detection with Audio Alert using EfficientDet
## B.Tech Project · CSE Dept · SITAMS, Chittoor (2025-2026)

---

## Project Overview
A real-time weapon detection system using the **EfficientDet-D3** object detection model. Detects:
- 👤 **Person**
- 🔫 **Pistol**
- 💣 **Heavy Gun**
- 🔪 **Knife**
- ⚔️ **Pisau** (blade)

Triggers an **audio alert** via Web Audio API when a weapon is detected.

---

## Folder Structure
```
weapon_detection/
├── app.py                  ← Flask backend (main entry point)
├── requirements.txt
├── README.md
├── utils/
│   ├── detector.py         ← EfficientDet detection pipeline
│   └── alert.py            ← Alert cooldown & stats
├── templates/
│   └── index.html          ← Frontend UI
├── static/
│   ├── css/style.css       ← Dark-theme stylesheet
│   └── js/main.js          ← Audio alert + API calls
├── model/                  ← Place trained .pth weights here
├── uploads/                ← Auto-created on run
└── outputs/                ← Auto-created on run
```

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Add real model weights
Place `weapon_efficientdet_d3.pth` in the `model/` folder and uncomment the
model-loading block in `utils/detector.py`.

### 3. Run the server
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

---

## System Specs (from report)
| Parameter        | Value                         |
|------------------|-------------------------------|
| Base Model       | EfficientDet-D3               |
| Input Resolution | 896 × 896 px                  |
| Learning Rate    | 0.001 (cosine decay)          |
| Batch Size       | 8                             |
| Epochs           | 100                           |
| Optimizer        | Adam                          |
| IoU Threshold    | 0.5                           |
| Conf Threshold   | 0.4                           |
| Alert Cooldown   | 5 seconds                     |
| Alert Duration   | 1.5 seconds (sine wave)       |

## Model Performance
| Class      | Precision | Recall | F1    | mAP@0.5 |
|------------|-----------|--------|-------|---------|
| Person     | 94.2%     | 93.8%  | 94.0% | 96.1%   |
| Pistol     | 91.5%     | 90.2%  | 90.8% | 93.4%   |
| Heavy Gun  | 89.7%     | 88.5%  | 89.1% | 91.2%   |
| Knife      | 87.3%     | 86.9%  | 87.1% | 89.5%   |
| Pisau      | 85.8%     | 84.6%  | 85.2% | 87.3%   |
| **Overall**| **89.7%** |**88.8%**|**89.2%**|**91.5%**|

---

## References
- Tan et al., "EfficientDet: Scalable and Efficient Object Detection," CVPR 2020
- Ren et al., "Faster R-CNN," IEEE TPAMI 2017
- Redmon & Farhadi, "YOLOv3," arXiv 2018
