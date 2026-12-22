"""
India Unemployment Analysis (2010-2024)
Author : Basavaraj Biradar
Data   : World Bank Open Data + PLFS 2023-24 (MoSPI)

Steps:
    1. Load the data
    2. Check and clean the data
    3. Summary statistics
    4. ML forecast for 2025-2027 (Linear Regression)
    5. Make 8 charts
    6. Key insights

Run from the project folder:  python Python/unemployment_analysis.py
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.linear_model import LinearRegression

os.makedirs("Images", exist_ok=True)

RATE_COLUMNS = ["Overall_Rate", "Female_Rate", "Male_Rate", "Youth_Rate"]
PLFS_ALL_INDIA_RATE = 3.2  # all-India rate from PLFS 2023-24, used as a reference line


def print_heading(text):
    print("\n" + "=" * 60)
    print("  " + text)
    print("=" * 60)


def save_chart(file_name):
    plt.tight_layout()
    plt.savefig("Images/" + file_name, dpi=150)
    plt.close()
    print("  Saved: Images/" + file_name)


# ─────────────────────────────────────────────────────────────
# STEP 1: Load the data
# ─────────────────────────────────────────────────────────────
print_heading("STEP 1: LOAD THE DATA")

df = pd.read_csv("Dataset/india_unemployment_real.csv")
states = pd.read_csv("Dataset/plfs_2023_24_states.csv")
education = pd.read_csv("Dataset/plfs_2023_24_education.csv")

print(f"  World Bank data : {df.shape[0]} rows x {df.shape[1]} columns")
print(f"  PLFS states     : {len(states)} states")
print(f"  PLFS education  : {len(education)} education levels")
print(df)


# ─────────────────────────────────────────────────────────────
# STEP 2: Check and clean the data
# ─────────────────────────────────────────────────────────────
print_heading("STEP 2: CHECK AND CLEAN THE DATA")

print("  Missing values :", df.isnull().sum().sum())
print("  Duplicate rows :", df.duplicated().sum())

df = df.drop_duplicates().dropna()

missing_years = [year for year in range(2010, 2025) if year not in df["Year"].values]
print("  Missing years  :", missing_years)

lowest_value = df[RATE_COLUMNS].min().min()
highest_value = df[RATE_COLUMNS].max().max()
print(f"  All rates between 0 and 100%: {lowest_value >= 0 and highest_value <= 100}")

print("  Missing values in PLFS files:", states.isnull().sum().sum() + education.isnull().sum().sum())
print("\n  Column types:")
print(df.dtypes)

# The 2020 jump is the COVID-19 lockdown, a real event, so we keep it.


# ─────────────────────────────────────────────────────────────
# STEP 3: Summary statistics
# ─────────────────────────────────────────────────────────────
print_heading("STEP 3: SUMMARY STATISTICS")

overall = df["Overall_Rate"]
peak_year = df.loc[overall.idxmax(), "Year"]
lowest_years = df[overall == overall.min()]["Year"].tolist()

print(f"  Mean rate    : {overall.mean():.2f}%")
print(f"  Median rate  : {overall.median():.2f}%")
print(f"  Std deviation: {overall.std():.2f}%")
print(f"  Highest      : {overall.max()}% in {peak_year}")
print(f"  Lowest       : {overall.min()}% in {lowest_years}")
print()
print(df[RATE_COLUMNS].describe().round(2))


# ─────────────────────────────────────────────────────────────
# STEP 4: ML forecast for 2025-2027 (Linear Regression)
# ─────────────────────────────────────────────────────────────
print_heading("STEP 4: ML FORECAST (LINEAR REGRESSION)")

X = df[["Year"]]          # input: year
y = df["Overall_Rate"]    # output: unemployment rate

model = LinearRegression()
model.fit(X, y)
r2 = model.score(X, y)    # R² score: how well the straight line fits (1 = perfect)

future = pd.DataFrame({"Year": [2025, 2026, 2027]})
future["Predicted_Rate"] = model.predict(future).round(2)

print(f"  Trend per year : {model.coef_[0]:.3f} percentage points")
print(f"  R² score       : {r2:.2f}")
for year, rate in zip(future["Year"], future["Predicted_Rate"]):
    print(f"  {year} -> {rate}%")


# ─────────────────────────────────────────────────────────────
# STEP 5: Charts
# ─────────────────────────────────────────────────────────────
print_heading("STEP 5: CHARTS")

latest = df.iloc[-1]   # last row = 2024
years = df["Year"]

# Chart 1: overall trend + ML forecast
trend_years = pd.DataFrame({"Year": range(2010, 2028)})
plt.figure(figsize=(12, 5))
plt.plot(years, overall, color="red", marker="o", linewidth=2, label="Actual")
plt.fill_between(years, overall, alpha=0.15, color="red")
plt.plot(trend_years["Year"], model.predict(trend_years), color="gray", linestyle=":",
         label="Linear trend (ML model)")
plt.plot(future["Year"], future["Predicted_Rate"], color="orange", marker="s",
         linestyle="--", linewidth=2, label="ML forecast")
for year, rate in zip(years, overall):
    plt.text(year, rate + 0.15, f"{rate}%", ha="center", fontsize=7, fontweight="bold")
for year, rate in zip(future["Year"], future["Predicted_Rate"]):
    plt.text(year, rate + 0.15, f"{rate}%", ha="center", fontsize=7, fontweight="bold", color="darkorange")
plt.title("India Unemployment Rate 2010-2024 + ML Forecast (World Bank)")
plt.xticks(trend_years["Year"], rotation=45)
plt.xlabel("Year")
plt.ylabel("Rate (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
save_chart("01_trend.png")

# Chart 2: male vs female
plt.figure(figsize=(12, 5))
plt.plot(years, df["Male_Rate"], color="steelblue", marker="o", linewidth=2, label="Male")
plt.plot(years, df["Female_Rate"], color="crimson", marker="o", linewidth=2, label="Female")
plt.fill_between(years, df["Male_Rate"], df["Female_Rate"], alpha=0.1, color="purple")
plt.title("India Unemployment: Male vs Female (World Bank)")
plt.xticks(years)
plt.xlabel("Year")
plt.ylabel("Rate (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
save_chart("02_gender.png")

# Chart 3: overall vs youth
plt.figure(figsize=(12, 5))
plt.plot(years, overall, color="green", marker="o", linewidth=2, label="Overall")
plt.plot(years, df["Youth_Rate"], color="red", marker="o", linewidth=2, label="Youth (15-24)")
plt.fill_between(years, overall, df["Youth_Rate"], alpha=0.1, color="orange")
plt.title("Overall vs Youth Unemployment in India (World Bank)")
plt.xticks(years)
plt.xlabel("Year")
plt.ylabel("Rate (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
save_chart("03_youth_vs_overall.png")

# Chart 4: all groups in 2024
group_names = ["Overall", "Male", "Female", "Youth (15-24)"]
group_rates = [latest["Overall_Rate"], latest["Male_Rate"], latest["Female_Rate"], latest["Youth_Rate"]]
plt.figure(figsize=(9, 5))
plt.bar(group_names, group_rates, color=["steelblue", "green", "crimson", "orange"], width=0.6)
for i, rate in enumerate(group_rates):
    plt.text(i, rate + 0.2, f"{rate}%", ha="center", fontsize=11, fontweight="bold")
plt.title("India Unemployment by Group - 2024 (World Bank)")
plt.ylabel("Rate (%)")
plt.grid(axis="y", linestyle="--", alpha=0.5)
save_chart("04_groups_2024.png")

# Chart 5: correlation heatmap
plt.figure(figsize=(8, 5))
sns.heatmap(df[RATE_COLUMNS].corr(), annot=True, fmt=".2f", cmap="coolwarm",
            vmin=-1, vmax=1, linewidths=0.5)
plt.title("Correlation Heatmap - India Unemployment Groups")
save_chart("05_heatmap.png")

# Chart 6: year-over-year change
df["Change"] = overall.diff().fillna(0)   # this year minus last year
colors = []
for change in df["Change"]:
    if change < 0:
        colors.append("green")   # unemployment went down
    else:
        colors.append("red")     # unemployment went up
plt.figure(figsize=(12, 5))
plt.bar(years, df["Change"], color=colors, width=0.6)
plt.axhline(0, color="black", linewidth=0.8)
plt.title("Year-over-Year Change (Green = Improved, Red = Worsened)")
plt.xticks(years)
plt.xlabel("Year")
plt.ylabel("Change (percentage points)")
plt.grid(axis="y", linestyle="--", alpha=0.5)
save_chart("06_yoy_change.png")

# Chart 7: state-wise rates (PLFS 2023-24)
states = states.sort_values("Rate", ascending=False)
state_colors = []
for rate in states["Rate"]:
    if rate > 5:
        state_colors.append("#e74c3c")   # red: very high
    elif rate > 3:
        state_colors.append("#e67e22")   # orange: above 3%
    else:
        state_colors.append("#27ae60")   # green: low
plt.figure(figsize=(13, 5))
plt.bar(states["State"], states["Rate"], color=state_colors, width=0.6)
for i, rate in enumerate(states["Rate"]):
    plt.text(i, rate + 0.15, f"{rate}%", ha="center", fontsize=9, fontweight="bold")
plt.axhline(PLFS_ALL_INDIA_RATE, color="gray", linestyle="--", linewidth=1,
            label=f"All India ({PLFS_ALL_INDIA_RATE}%)")
plt.title("State-wise Unemployment Rate in India 2023-24 (PLFS, MoSPI)")
plt.ylim(0, states["Rate"].max() + 1)
plt.xlabel("State")
plt.ylabel("Rate (%)")
plt.xticks(rotation=20)
plt.legend()
plt.grid(axis="y", linestyle="--", alpha=0.5)
save_chart("07_state_wise.png")

# Chart 8: education paradox (PLFS 2023-24)
edu_colors = ["#27ae60", "#2ecc71", "#3498db", "#5dade2", "#e67e22", "#e74c3c", "#c0392b"]
plt.figure(figsize=(9, 5))
plt.barh(education["Education"], education["Rate"], color=edu_colors, height=0.55)
for i, rate in enumerate(education["Rate"]):
    plt.text(rate + 0.2, i, f"{rate}%", va="center", fontsize=12, fontweight="bold")
plt.axvline(PLFS_ALL_INDIA_RATE, color="gray", linestyle="--", linewidth=1,
            label=f"All India ({PLFS_ALL_INDIA_RATE}%)")
plt.title("Education Paradox - Graduates Face the Highest Unemployment (PLFS 2023-24)")
plt.xlim(0, education["Rate"].max() + 2)
plt.xlabel("Rate (%)")
plt.legend(loc="lower right")
plt.grid(axis="x", linestyle="--", alpha=0.5)
save_chart("08_education.png")


# ─────────────────────────────────────────────────────────────
# STEP 6: Key insights (calculated from the data)
# ─────────────────────────────────────────────────────────────
print_heading("STEP 6: KEY INSIGHTS")

biggest_drop = df.loc[df["Change"].idxmin()]
youth_times = latest["Youth_Rate"] / latest["Overall_Rate"]
women_lower_from = df[df["Female_Rate"] < df["Male_Rate"]]["Year"].min()

top_state = states.iloc[0]      # sorted high to low, so first = highest
low_state = states.iloc[-1]     # last = lowest
top_edu = education.loc[education["Rate"].idxmax()]
low_edu = education.loc[education["Rate"].idxmin()]

print(f"  1. COVID shock: unemployment peaked at {overall.max()}% in {peak_year}")
print(f"  2. Recovery: it fell to {overall.min()}% by {lowest_years[0]}; the biggest one-year "
      f"drop was in {biggest_drop['Year']:.0f} ({biggest_drop['Change']:.2f} points)")
print(f"  3. Youth (15-24) unemployment is {latest['Youth_Rate']}% in 2024, "
      f"about {youth_times:.1f}x the overall rate")
print(f"  4. Women's rate has been lower than men's since {women_lower_from} "
      f"(2024: {latest['Female_Rate']}% vs {latest['Male_Rate']}%)")
print(f"  5. {top_state['State']} ({top_state['Rate']}%) has about "
      f"{top_state['Rate'] / low_state['Rate']:.1f}x the unemployment of "
      f"{low_state['State']} ({low_state['Rate']}%) - PLFS 2023-24")
print(f"  6. {top_edu['Education']}s face {top_edu['Rate']}% unemployment vs "
      f"{low_edu['Rate']}% for people who are not literate - PLFS 2023-24")
print(f"  7. The ML trend points to about {future['Predicted_Rate'].iloc[-1]}% by 2027 "
      f"(R² {r2:.2f}, so a rough guide only)")

print("\n  Data: World Bank Open Data + PLFS 2023-24 (MoSPI)")
print("  Author: Basavaraj Biradar")
