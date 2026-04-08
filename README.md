# 🥐 Sariwangi Bakery Production Prediction System

[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)]()
[![Fuzzy Logic](https://img.shields.io/badge/AI-Fuzzy%20Logic-purple)]()
[![Method](https://img.shields.io/badge/method-Mamdani%20%26%20Tsukamoto-blueviolet)]()
[![GUI](https://img.shields.io/badge/interface-Desktop%20App-lightgrey)]()
[![Visualization](https://img.shields.io/badge/visualization-Matplotlib-orange)]()
[![Data](https://img.shields.io/badge/data-Pandas-yellow)]()
[![Export](https://img.shields.io/badge/export-PDF%20%26%20Excel-success)]()
[![Status](https://img.shields.io/badge/status-active-brightgreen)]()

---

A desktop-based application that helps estimate daily bread production using **Fuzzy Logic (Mamdani and Tsukamoto methods)**, combined with an adaptive distribution system for each product type.

This project simulates real-world decision making in a bakery environment, where production must consider multiple uncertain factors such as sales trends, remaining stock, and customer demand.

> **Note:** The source code uses Bahasa Indonesia naming, while this documentation is written in English for better readability.

---

## 🚀 Features

### 🔢 Production Prediction
- Predicts total daily production using **Fuzzy Inference System**
- Supports:
  - **Mamdani**
  - **Tsukamoto**
- Based on:
  - Sales history  
  - Remaining stock  
  - Number of customers  
  - Day type (**weekday / weekend**)  
  - Special events (**yes / no**)  

---

### 🧠 Explainable Fuzzy Process
- Displays **active rules (α > 0)**
- Shows **membership values**
- Provides step-by-step process:
  - **Fuzzification**  
  - **Rule evaluation**  
  - **Defuzzification**

---

### 📦 Adaptive Distribution
- Automatically distributes production into multiple bread types  
- Adjusts based on **remaining stock per item**  
- Prevents overproduction  

---

### 📊 Visualization
- Membership function graphs  
- Input-output relationship  
- Highlighted fuzzy areas  

---

### 🧾 History & Export
- Save prediction results  
- Filter by:
  - Month & year  
  - Method  
  - Day type  
  - Special events  
- Export to:
  - **PDF**  
  - **Excel**

---

### 🖥️ User Interface
- Built with **CustomTkinter**  
- Clean and structured layout  
- Auto-calculated stock input  
- Calendar picker  

---

## 🧩 How It Works

1. User inputs operational data  
2. System processes data using fuzzy logic  
3. Generates total production prediction  
4. Distributes production per bread type  
5. Results are visualized and stored  

---

## 🛠️ Technologies Used

- **Python**  
- **CustomTkinter**  
- **NumPy**  
- **Matplotlib**  
- **ReportLab**  
- **Pandas**

---

## 📁 Project Structure

```bash
├── main.py
├── gui.py
├── fuzzy_logic.py
├── fuzzy_config.py
├── distribusi_logic.py
├── prediction_history.json
├── README.md
├── requirements.txt
│
├── UI/
│   ├── input_panel.py
│   ├── visualisasi.py
│   ├── inferensi_tab.py
│   ├── riwayat_tab.py
│   ├── info_panel.py
│   └── calendar_widget.py
```
---
## ⚙️ How to Run
1. Clone repository
```bash
git clone https://github.com/lifadz/bakery-production-prediction-system.git
```
2. Install dependencies
```bash
pip install -r requirements.txt
```
3. Run the application
```bash
python main.py
```
---
## 📊 Sample Data
The project includes a sample file:
```bash
prediction_history.json
```
This file contains previously saved prediction results, including:

- Input parameters
- Selected method (Mamdani / Tsukamoto)
- Total production output
- Distribution per product

It is used for:

- Demonstration purposes
- Testing the history and filtering features

The data is stored locally in JSON format and can be extended for further analysis or integration.

---
## 💡 Key Idea
This system applies fuzzy logic to handle uncertainty in production planning.
Instead of fixed rules, it mimics human reasoning to produce more flexible decisions.

---
## 🎯 Purpose
- Fuzzy Logic implementation  
- Decision Support System 
- Desktop-based analytical application  
---

## 🚫 Limitations
- No real-time data integration  
- No prediction accuracy evaluation  
- Rules are manually defined  
