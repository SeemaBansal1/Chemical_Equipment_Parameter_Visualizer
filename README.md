# 🧪 Chemical Equipment Parameter Visualizer

A hybrid application for analyzing chemical equipment CSV data with real-time visualizations and PDF report generation.

![Python](https://img.shields.io/badge/Python-3.10+-3776ab?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.0-092e20?logo=django)
![React](https://img.shields.io/badge/React-19-61dafb?logo=react)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15-41cd52?logo=qt)

## 📋 Overview

This project provides a complete solution for visualizing chemical equipment parameters (Flowrate, Pressure, Temperature) from CSV data. It features:

- **Django REST Backend** - Process CSVs, calculate analytics, generate PDF reports
- **React Web Dashboard** - Modern UI with interactive Chart.js visualizations
- **PyQt5 Desktop Client** - Native application with Matplotlib charts

---

## 🏗️ Project Structure

```
├── backend/                 # Django REST Framework API
│   ├── api/
│   │   ├── models.py       # UploadHistory model
│   │   ├── views.py        # API endpoints
│   │   ├── analytics.py    # Pandas CSV processing
│   │   └── pdf_generator.py # ReportLab PDF utility
│   └── backend/            # Django settings
├── web-client/             # React + Vite + Tailwind CSS
│   └── src/
│       ├── components/     # FileUpload, Dashboard, DataTable
│       └── api.js          # Axios HTTP client
├── desktop-client/         # PyQt5 + Matplotlib
│   └── main.py
├── sample_data.csv         # Test data
└── requirements.txt        # Python dependencies
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Setup Backend
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run migrations
cd backend
python manage.py migrate

# Start server
python manage.py runserver
```
> API available at: http://localhost:8000/api/

### 2. Setup Web Client
```bash
cd web-client
npm install
npm run dev
```
> Dashboard at: http://localhost:5173

### 3. Run Desktop Client
```bash
# Activate venv first
python desktop-client/main.py
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload/` | Upload CSV file, returns analytics |
| `GET` | `/api/history/` | Get last 5 upload records |
| `GET` | `/api/history/<id>/` | Get specific upload details |
| `GET` | `/api/report/<id>/` | Download PDF report |

---

## 📊 CSV Format

```csv
Equipment Name,Type,Flowrate,Pressure,Temperature
Pump A,Centrifugal,150.5,45.2,28.3
Valve B,Gate,0,32.1,25.0
Compressor C,Reciprocating,500.0,120.5,55.8
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
|-------|--------------|
| **Backend** | Django 6.0, Django REST Framework, Pandas, ReportLab, SQLite |
| **Web Client** | React 19, Vite, Chart.js, Tailwind CSS, Axios |
| **Desktop Client** | PyQt5, Matplotlib, Requests |

---

## ✨ Features

### Analytics
- Average Flowrate, Pressure, Temperature calculation
- Equipment type distribution
- Stores last 5 uploads with full data

### Visualizations
- Bar charts for parameter averages
- Pie/Doughnut charts for type distribution
- Sortable, searchable data tables

### Reports
- Professional PDF generation with ReportLab
- Styled tables and statistics summary
- One-click download from web or desktop

---

## 📄 License

MIT License - feel free to use for your projects!
