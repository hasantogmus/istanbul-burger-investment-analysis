<div align="center">

# 🍔 Istanbul Burger Restaurant Investment Analysis

### NLP-Powered Spatial Opportunity Detection Using Fine-Tuned BERT & GIS

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![HuggingFace](https://img.shields.io/badge/🤗_Transformers-BERT-FFD21E?style=for-the-badge)](https://huggingface.co/savasy/bert-base-turkish-sentiment-cased)
[![QGIS](https://img.shields.io/badge/QGIS-Spatial_Analysis-93B023?style=for-the-badge&logo=qgis&logoColor=white)](https://qgis.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Accuracy](https://img.shields.io/badge/Model_Accuracy-93%25-00C853?style=for-the-badge)]()

<br/>

> **Can we find the best location for a new burger restaurant using only customer complaints?**  
> This project proves the answer is **yes** — by mining 1,150+ Google Maps reviews with a fine-tuned Turkish BERT model, deriving a novel *Dissatisfaction Index*, and mapping underperforming areas via GIS.

</div>

---

## 📌 Overview

Traditional restaurant site-selection relies on foot traffic and demographics. This project takes a **data-driven NLP approach**: instead of asking *"Where are the most people?"*, we ask *"Where are customers most unhappy with existing options?"* — then recommend those locations as **Blue Ocean investment opportunities**.

| Metric | Value |
|---|---|
| 🏙️ Study Area | Istanbul — Kadıköy, Beşiktaş, Şişli, Üsküdar |
| 🍽️ Restaurants Analyzed | **97** burger restaurants |
| 💬 Reviews Processed | **1,150+** Google Maps reviews |
| 🎯 Model Accuracy | **93%** (Fine-tuned BERT) |
| 🔴 High-Risk Opportunity Zones | **18** locations identified |

---

## 🏗️ Architecture & Methodology

```
┌─────────────────────────────────────────────────────────────────┐
│                      DATA COLLECTION                            │
│   Google Maps API  →  97 Restaurants  →  1,150+ Reviews         │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    HYBRID NLP ENGINE                             │
│                                                                 │
│   ┌─────────────────────┐    ┌────────────────────────────┐     │
│   │  Fine-Tuned BERT    │    │  Rule-Based Service Layer  │     │
│   │  (Turkish Sentiment)│ +  │  ("garson", "soğuk", etc.) │     │
│   │  Accuracy: 93%      │    │  Operational Fault Detect  │     │
│   └─────────────────────┘    └────────────────────────────┘     │
│                               ▼                                 │
│              Dissatisfaction Index (ME)                          │
│     ME = (Neg_Ratio × 0.4 + OpsFault_Ratio × 0.6) × 100       │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                   SPATIAL ANALYSIS (QGIS)                       │
│   Kernel Density Estimation  ·  Graduated Symbology             │
│   Cluster Detection  ·  400m Buffer Zones                       │
│                               ▼                                 │
│          🔴 Blue Ocean Opportunities Identified                 │
└─────────────────────────────────────────────────────────────────┘
```

### 🔬 Key Innovation: The Dissatisfaction Index (ME)

Rather than simply classifying reviews as positive/negative, we engineered a **composite metric** that weighs *operational failures* (service complaints, hygiene, speed) **1.5× more** than general negativity — because fixable business problems represent real investment alpha.

```
ME = (General Negative Ratio × 0.4) + (Operational Failure Ratio × 0.6) × 100
```

Restaurants scoring **> 25** are flagged as **High-Risk / High-Opportunity** zones.

---

## 🗺️ Spatial Analysis Results (QGIS)

<div align="center">

| Restaurant Distribution | Customer Density & Clustering |
|:---:|:---:|
| ![Distribution](maps/img2.jpg) | ![Clustering](maps/img3.jpg) |

| Dissatisfaction Heatmap | Opportunity vs Saturated Zones |
|:---:|:---:|
| ![Heatmap](maps/img4.jpg) | ![Opportunities](maps/img1.jpg) |

| High Demand × High Complaint Overlap | 400m Influence Radius |
|:---:|:---:|
| ![Overlap](maps/img5.jpg) | ![Buffer](maps/img6.jpg) |

</div>

### 📊 Key Findings

- **Üsküdar** — Highest potential: 60% of restaurants have ME > 30, indicating severe service gaps despite high demand. Recommended as the **#1 investment district**.
- **Kadıköy & Beşiktaş** — Saturated market (Red Ocean): High restaurant density, lower ME scores (15-20 avg). Entry barrier is high.
- **Şişli** — Selective pockets of opportunity detected in central zones.

---

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| **NLP / Deep Learning** | 🤗 Transformers, PyTorch, BERT (`savasy/bert-base-turkish-sentiment-cased`) |
| **Data Processing** | Pandas, NumPy, scikit-learn |
| **Geospatial / GIS** | QGIS, Folium, GeoPandas |
| **Web Scraping** | Selenium, undetected-chromedriver |
| **Dashboard** | Streamlit |
| **Report Generation** | ReportLab (IEEE-format PDF) |

---

## 📂 Project Structure

```
istanbul-burger-investment-analysis/
│
├── src/                          # Source code
│   ├── veri_robust.py            # Google Maps data scraper (Selenium)
│   ├── clean_data.py             # Data preprocessing & cleaning
│   ├── egitim_modeli.py          # BERT fine-tuning pipeline
│   ├── nlp.py                    # Sentiment analysis & Dissatisfaction Index
│   ├── model_performans.py       # Model evaluation (Accuracy, F1, Confusion Matrix)
│   ├── app.py                    # Streamlit interactive dashboard
│   ├── restore_and_balance.py    # Data restoration utility
│   └── create_paper_pdf.py       # IEEE-format academic paper generator
│
├── data/                         # Datasets & results
│   ├── hamburgerciler.csv        # Raw review dataset (1,150+ reviews)
│   ├── bert_analiz_sonuclari.csv # Per-review BERT predictions
│   ├── akademik_ozet.csv         # Restaurant-level summary with ME scores
│   └── model_karnesi.txt         # Model performance report
│
├── maps/                         # QGIS spatial analysis outputs
│   ├── img1.jpg                  # Opportunity vs saturated zones
│   ├── img2.jpg                  # Restaurant distribution map
│   ├── img3.jpg                  # Customer density & clustering
│   ├── img4.jpg                  # Dissatisfaction heatmap
│   ├── img5.jpg                  # Supply-demand overlap analysis
│   └── img6.jpg                  # 400m influence radius buffers
│
├── docs/                         # Documentation
│   └── Proje_Bildirisi.pdf       # Academic paper (IEEE format)
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- QGIS 3.x (for spatial analysis — optional)
- ~500MB disk space (for BERT model weights)

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/istanbul-burger-investment-analysis.git
cd istanbul-burger-investment-analysis

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Usage

```bash
# 1. Scrape restaurant data from Google Maps (requires Chrome)
python src/veri_robust.py

# 2. Clean and preprocess the dataset
python src/clean_data.py

# 3. Fine-tune the BERT model on your labeled data
python src/egitim_modeli.py

# 4. Run NLP analysis & generate Dissatisfaction Index
python src/nlp.py

# 5. Evaluate model performance
python src/model_performans.py

# 6. Launch the interactive Streamlit dashboard
streamlit run src/app.py
```

---

## 📈 Model Performance

| Class | Precision | Recall | F1-Score |
|---|:---:|:---:|:---:|
| Negative (Risk) | 0.93 | 0.93 | 0.93 |
| Neutral | 0.91 | 0.90 | 0.91 |
| Positive | 0.95 | 0.96 | 0.95 |
| **Overall Accuracy** | | | **93%** |

> The model was fine-tuned on **150 manually labeled restaurant reviews** using the `savasy/bert-base-turkish-sentiment-cased` base model, adapted specifically for the food service domain.

---

## 📄 Academic Paper

The full IEEE-format academic paper is available in [`docs/Proje_Bildirisi.pdf`](docs/Proje_Bildirisi.pdf).

**Title:** *Spatial Opportunity Analysis for Hamburger Restaurant Investment in Istanbul Based on Natural Language Processing*

**Authors:** Esra Sülün & Hasan Toğmuş — Pamukkale University, Computer Engineering

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.

---

## 📜 License

This project is for academic and portfolio purposes. Please cite appropriately if you use any part of this work.

---

<div align="center">

**Built with ❤️ at Pamukkale University**

*Natural Language Processing Course Project — 2025*

</div>
