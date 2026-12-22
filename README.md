# 📊 India Unemployment Analysis (2010–2024)

> **Real data: World Bank API + PLFS 2023-24 (MoSPI) | Python | Pandas | Matplotlib | Seaborn | Scikit-learn | ML Prediction**

---

## 🔍 Problem Statement

Despite being one of the fastest-growing economies, India faces a serious unemployment challenge. A large youth population, education-jobs mismatch, and gender gap affect millions of families every year.

This project analyzes **India unemployment data (2010–2024)**: overall, male, female and youth rates from the **World Bank Open Data API**, plus education-level and state-wise rates from India's official **PLFS 2023-24 survey (MoSPI)** — and uses **Machine Learning** to predict future trends.

---

## 🎯 Objectives

| # | Question |
|---|---|
| Q1 | How has unemployment changed from 2010 to 2024? |
| Q2 | Which gender is more affected? |
| Q3 | How much higher is youth (15–24) unemployment than the overall rate? |
| Q4 | Does more education guarantee a job in India? |
| Q5 | Which states have the highest/lowest unemployment? |
| Q6 | What will unemployment look like in 2025–2027? |

---

## 📁 Project Structure

```
india-unemployment-analysis/
├── Dataset/
│   ├── india_unemployment_real.csv   ← World Bank data (2010–2024)
│   ├── plfs_2023_24_states.csv       ← PLFS state-wise rates
│   └── plfs_2023_24_education.csv    ← PLFS rates by education level
├── Python/
│   └── unemployment_analysis.py      ← Full analysis, step by step
├── Images/
│   └── (8 charts)
├── requirements.txt
└── README.md
```

---

## ▶️ How to Run

```bash
pip install -r requirements.txt
python Python/unemployment_analysis.py
```

The script prints the results of each step and saves the 8 charts in `Images/`.
To download the latest numbers from the World Bank, set `DOWNLOAD_FRESH_DATA = True` at the top of the script.

---

## 🪜 Analysis Steps

| Step | What happens |
|---|---|
| 1. Load the data | Reads the 3 CSV files (downloads the World Bank data from its API if the file is missing) |
| 2. Check and clean | Missing values, duplicates, missing years, numeric types, rates between 0 and 100% |
| 3. Summary statistics | Mean, median, standard deviation, highest and lowest year |
| 4. ML forecast | Linear Regression on 2010–2024, forecast for 2025–2027 |
| 5. Charts | 8 charts with Matplotlib and Seaborn |
| 6. Key insights | Every insight is calculated from the data, not typed in |

---

## 🗂️ Dataset

| Detail | Info |
|---|---|
| Source | [World Bank Open Data](https://data.worldbank.org) + [PLFS 2023-24, MoSPI](https://www.mospi.gov.in) |
| Rows | 15 (2010–2024) |
| Columns | Year, Overall_Rate, Female_Rate, Male_Rate, Youth_Rate |
| World Bank indicators | SL.UEM.TOTL.ZS, SL.UEM.TOTL.FE.ZS, SL.UEM.TOTL.MA.ZS, SL.UEM.1524.ZS |
| Format | CSV |
| Education & state figures | PLFS 2023-24, usual status, age 15+ (`plfs_2023_24_education.csv`, `plfs_2023_24_states.csv`) |

> **Note:** World Bank figures are ILO modelled estimates, while PLFS is India's official labour survey, so their overall rates differ slightly (World Bank 2024: 4.2%, PLFS 2023-24: 3.2%).

---

## 🛠️ Tools & Technologies

- **Python** — Core language
- **Pandas** — Data loading & manipulation
- **Matplotlib** — Charts & visualizations
- **Seaborn** — Heatmap & styled charts
- **Scikit-learn** — Linear Regression ML model
- **World Bank API** — Data download (urllib + json)
- **Git & GitHub** — Version control

---

## 🧹 Data Cleaning

- ✅ No missing values
- ✅ No duplicate rows
- ✅ No missing years (2010–2024 complete)
- ✅ All rates are numeric and between 0 and 100%
- ✅ COVID-19 spike (2020) kept, because it is a real event, not an error

---

## 📈 EDA – Summary Statistics

| Metric | Value |
|---|---|
| Mean Rate | 6.84% |
| Median Rate | 7.63% |
| Std Deviation | 1.35% |
| Lowest Rate | 4.17% (2023 and 2024) |
| Highest Rate | 7.86% (2020 – COVID) |
| ML Prediction 2025 | 4.96% |
| ML Prediction 2026 | 4.73% |
| ML Prediction 2027 | 4.49% |
| ML model fit (R²) | 0.61 |

---

## 📊 Visualizations

### 1. Unemployment Trend + ML Prediction
![Trend](Images/01_trend.png)

### 2. Male vs Female Unemployment
![Gender](Images/02_gender.png)

### 3. Overall vs Youth Unemployment
![Youth](Images/03_youth_vs_overall.png)

### 4. All Groups in 2024
![Groups](Images/04_groups_2024.png)

### 5. Correlation Heatmap
![Heatmap](Images/05_heatmap.png)

### 6. Year-over-Year Change
![YoY](Images/06_yoy_change.png)

### 7. State-wise Unemployment
![States](Images/07_state_wise.png)

### 8. Education Paradox
![Education](Images/08_education.png)

---

## 💡 Key Insights

1. **COVID Shock (2020)** — Unemployment peaked at 7.86%, the highest in the period
2. **Strong Recovery** — Dropped from 7.86% (2020) to 4.17% (2023) in just 3 years; the biggest one-year drop was in 2022 (−1.56 points)
3. **Youth Crisis** — Youth (15–24) face 15.75% unemployment, about **3.8x** the overall rate
4. **Education Paradox** — Graduates face 13.0% unemployment vs only 0.2% for people who are not literate (PLFS 2023-24)
5. **State Inequality** — Kerala (7.2%) vs Gujarat (1.1%) — about a **6.5x gap** (PLFS 2023-24)
6. **Gender Gap** — Women's rate was slightly higher than men's until 2018, but lower since 2019 (2024: 4.09% vs 4.21%)
7. **ML Forecast** — The long-term trend points to about 4.5% by 2027 (R² 0.61, so a rough guide only)

---

## ✅ Conclusion

India's unemployment has fallen well below its COVID peak, but the problem is uneven: youth, graduates and states such as Kerala and Punjab face much higher rates than the national average.

---

## 📌 Recommendations

1. Reform education — focus on job skills, not just degrees
2. Create more jobs in high-unemployment states such as Kerala, Punjab and Telangana
3. Launch youth apprenticeship and internship programs
4. Connect colleges with employers through placement cells and industry projects

---

## 🔮 Future Improvements

- Try time-series models (such as ARIMA) for a better forecast
- Add district-level analysis
- Build an interactive Power BI / Tableau dashboard
- Correlation analysis with GDP, inflation, and population growth

---

**Author:** Basavaraj Biradar
**Data:** World Bank Open Data + PLFS 2023-24 (MoSPI)
**LinkedIn:** [linkedin.com/in/basavaraj-biradar-35781522b](https://linkedin.com/in/basavaraj-biradar-35781522b)
