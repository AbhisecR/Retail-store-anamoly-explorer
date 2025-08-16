# Retail Anomaly Detection MVP

This project is a **Retail Anomaly Detection System** built as a Data Science project.  
It helps retailers automatically detect unusual sales patterns and notifies them through email with detailed reports.

## 🚀 Features
- Detects anomalies in sales data across multiple stores and products.
- Supports **single-store** and **multi-store** analysis.
- Sends **automated email alerts** with detailed anomaly reports to store owners.
- Simple **Streamlit dashboard** to visualize anomalies and upload sales data.
- Configurable thresholds and methods for anomaly detection.
- Supports `.env` for secure email credentials and configuration.

## 🛠️ Tech Stack
- **Python 3.10+**
- **Streamlit** – interactive dashboard
- **Pandas / NumPy** – data processing
- **Scikit-learn / Statsmodels** – anomaly detection logic
- **Matplotlib** – visualization
- **SMTP (Gmail/Outlook)** – email alert system

## 📂 Project Structure
```
retail-anomaly-mvp_starter/
│── app/
│   └── streamlit_app.py      # Streamlit dashboard
│── src/
│   ├── anomaly_detection.py  # Core anomaly detection logic
│   ├── email_alert.py        # Email notification system
│   └── data_prep.py              # Helper functions
│── data/
│   └── sample_sales.csv      # Sample dataset
│── .env                      # Email credentials (not shared publicly)
│── requirements.txt          # Dependencies
│── README.md                 # Project documentation
```

## ⚡ Setup Instructions

1. **Clone the Repository**
   ```bash
   git clone https://github.com/AbhisecR/Retail-store-anamoly-explorer.git
   cd retail-store-anomaly-explorer   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate   # For Linux/Mac
   venv\Scripts\activate    # For Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup Environment Variables (`.env`)**
   Create a `.env` file with the following content:
   ```env
   EMAIL=your_email@example.com
   EMAIL_PASS=your_app_password
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   ```

5. **Run the App**
   ```bash
   streamlit run app/streamlit_app.py
   ```

## 📧 Email Alerts
- System automatically sends an email when anomalies are detected.  
- The email includes:
  - Store/Product affected
  - Date & Sales value
  - Probable cause of anomaly

## 📊 Example Use Case
- Retailer uploads weekly sales CSV.  
- System detects sudden spikes/drops in sales.  
- Retailer receives an **email alert** highlighting the issue, enabling faster decisions.

## 🔑 Key Benefits for Retailers
- **Save time**: Automated anomaly detection means no manual scanning of data.  
- **Improve accuracy**: Detects issues you might miss manually.  
- **Actionable insights**: Emails point to probable causes, helping take quick corrective steps.  

---
👨‍💻 Built by Abhishek R as a **Data Science project**.  
#Retail #DataScience #RetailAnalytics #MachineLearning #Python #AnomalyDetection #Streamlit
