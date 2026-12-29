# BankConnect CRM

### Banking Customer Relationship Management & Intelligence System

BankConnect CRM is an integrated banking analytics and customer relationship management platform designed to demonstrate data-driven relationship management, customer retention and business growth strategies.

## Key Features

- Interactive business dashboard with banking KPIs
- Customer profile management and registration
- Rule-based customer segmentation
- Cross-selling opportunity identification
- Machine learning-based churn risk scoring
- Sales lead management and conversion tracking
- Customer interaction and follow-up management
- Downloadable business reports

## Project Scale

| Component | Details |
|---|---|
| Historical customer records | 10,000 |
| Application pages | 7 |
| Customer segments | 6 |
| Machine learning algorithms | 2 |
| Database tables | 3 |
| Sales pipeline stages | 5 |
| Synthetic sales leads | 100 |
| Synthetic customer interactions | 60 |

## Technology Stack

- Python
- Streamlit
- SQLite and SQL
- Pandas and NumPy
- Plotly
- Scikit-learn
- Joblib

## Machine Learning

The application compares Logistic Regression and Random Forest classifiers using stratified cross-validation and ROC-AUC.

The selected model is evaluated using accuracy, precision, recall, F1-score and ROC-AUC on a held-out test dataset.

## Dataset

The project uses the publicly available Churn Modelling dataset containing 10,000 historical customer records.

Source: https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling

Sales leads and customer interactions are synthetically generated for demonstration purposes.

## Local Installation

```bash
pip install -r requirements.txt
python database.py
python train_model.py
python seed_demo_data.py
streamlit run app.py
```

## Business Applications

- Customer relationship management
- Customer retention prioritization
- Sales pipeline monitoring
- Customer engagement analysis
- Cross-selling opportunity identification
- Business performance reporting

## Future Scope

- Role-based authentication
- Hosted PostgreSQL database
- Automated follow-up notifications
- Model explainability and fairness evaluation
- Improved product suitability assessment

## Disclaimer

This project is an academic demonstration and is not affiliated with any banking institution. It does not process real banking transactions or determine financial product eligibility. Sales metrics are synthetic, and churn scores are intended for demonstration only.

## Developer

**Aditya Singh**

B.Tech – Electronics and Instrumentation Engineering

National Institute of Technology, Silchar