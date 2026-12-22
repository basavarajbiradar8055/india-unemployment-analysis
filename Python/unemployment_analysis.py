"""
India Unemployment Analysis (2010-2024)
=======================================
Author : Basavaraj Biradar
Data   : World Bank Open Data (ILO modelled estimates) + PLFS 2023-24 (MoSPI)

Steps in this script:
    Step 1  Load the data (downloads it from the World Bank API if the file is missing)
    Step 2  Check and clean the data
    Step 3  Summary statistics
    Step 4  Forecast 2025-2027 with Linear Regression
    Step 5  Make 8 charts (saved in the Images folder)
    Step 6  Key insights

How to run (from the project folder):
    pip install -r requirements.txt
    python Python/unemployment_analysis.py
"""

import json
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save charts as files without opening a window
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

# ── Settings ───────────────────────────────────────────────────────────────────
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "Dataset"
IMAGES_DIR = PROJECT_DIR / "Images"
IMAGES_DIR.mkdir(exist_ok=True)

WORLD_BANK_FILE = DATA_DIR / "india_unemployment_real.csv"
STATES_FILE = DATA_DIR / "plfs_2023_24_states.csv"
EDUCATION_FILE = DATA_DIR / "plfs_2023_24_education.csv"

# Change to True to download the latest numbers from the World Bank again
DOWNLOAD_FRESH_DATA = False

# World Bank indicator codes (unemployment as % of the labour force)
INDICATORS = {
    "Overall_Rate": "SL.UEM.TOTL.ZS",
    "Female_Rate": "SL.UEM.TOTL.FE.ZS",
    "Male_Rate": "SL.UEM.TOTL.MA.ZS",
    "Youth_Rate": "SL.UEM.1524.ZS",  # ages 15-24
}
RATE_COLUMNS = list(INDICATORS)

# All-India rate from PLFS 2023-24 (usual status, age 15+), used as a reference line
PLFS_ALL_INDIA_RATE = 3.2


def print_heading(text):
    print("\n" + "=" * 62)
    print(f"  {text}")
    print("=" * 62)


def save_chart(file_name):
    plt.tight_layout()
    plt.savefig(IMAGES_DIR / file_name, dpi=150)
    plt.close()
    print(f"  Saved: Images/{file_name}")


def download_world_bank_data():
    """Download India's unemployment rates for 2010-2024 from the World Bank API."""
    rows = {}
    for column, code in INDICATORS.items():
        url = (f"https://api.worldbank.org/v2/country/IND/indicator/{code}"
               "?format=json&date=2010:2024&per_page=100")
        with urllib.request.urlopen(url, timeout=30) as response:
            records = json.load(response)[1]  # [0] is page info, [1] is the data
        for record in records:
            if record["value"] is not None:
                year = int(record["date"])
                rows.setdefault(year, {"Year": year})[column] = round(record["value"], 2)

    data = pd.DataFrame(list(rows.values())).sort_values("Year")
    data = data[["Year"] + RATE_COLUMNS]
    data.to_csv(WORLD_BANK_FILE, index=False)
    print(f"  Downloaded {len(data)} years from the World Bank API -> {WORLD_BANK_FILE.name}")
    return data


# ══════════════════════════════════════════════════════════════════════════════
# STEP 1: Load the data
# ══════════════════════════════════════════════════════════════════════════════
print_heading("STEP 1: LOAD THE DATA")

if DOWNLOAD_FRESH_DATA or not WORLD_BANK_FILE.exists():
    df = download_world_bank_data()
else:
    df = pd.read_csv(WORLD_BANK_FILE)

states = pd.read_csv(STATES_FILE)
education = pd.read_csv(EDUCATION_FILE)

print(f"  World Bank data : {df.shape[0]} rows x {df.shape[1]} columns "
      f"({df['Year'].min()}-{df['Year'].max()})")
print(f"  PLFS states     : {len(states)} states")
print(f"  PLFS education  : {len(education)} education levels")
print(f"\n{df.to_string(index=False)}")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2: Check and clean the data
# ══════════════════════════════════════════════════════════════════════════════
print_heading("STEP 2: CHECK AND CLEAN THE DATA")

print(f"  Missing values  : {int(df.isnull().sum().sum())}")
print(f"  Duplicate rows  : {int(df.duplicated().sum())}")

df = df.drop_duplicates().dropna().sort_values("Year").reset_index(drop=True)
df["Year"] = df["Year"].astype(int)

all_years = set(range(df["Year"].min(), df["Year"].max() + 1))
missing_years = sorted(all_years - set(df["Year"]))
print(f"  Missing years   : {missing_years if missing_years else 'none'}")

numeric = all(pd.api.types.is_numeric_dtype(df[col]) for col in RATE_COLUMNS)
in_range = bool(df[RATE_COLUMNS].apply(lambda col: col.between(0, 100)).all().all())
print(f"  Rates numeric   : {numeric}")
print(f"  Rates in 0-100% : {in_range}")

for name, table in [("states", states), ("education", education)]:
    print(f"  PLFS {name:<10}: {int(table.isnull().sum().sum())} missing values")

# Note: the jump in 2020 is the COVID-19 lockdown, a real event, so it stays in the data.


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3: Summary statistics
# ══════════════════════════════════════════════════════════════════════════════
print_heading("STEP 3: SUMMARY STATISTICS")

overall = df["Overall_Rate"]
peak_year = int(df.loc[overall.idxmax(), "Year"])
lowest_years = df.loc[overall == overall.min(), "Year"].tolist()

print(f"  Mean rate    : {overall.mean():.2f}%")
print(f"  Median rate  : {overall.median():.2f}%")
print(f"  Std deviation: {overall.std():.2f}%")
print(f"  Highest      : {overall.max()}% ({peak_year})")
print(f"  Lowest       : {overall.min()}% ({' and '.join(map(str, lowest_years))})")
print(f"\n{df[RATE_COLUMNS].describe().round(2).to_string()}")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 4: Forecast 2025-2027 with Linear Regression
# ══════════════════════════════════════════════════════════════════════════════
print_heading("STEP 4: ML FORECAST (LINEAR REGRESSION)")

model = LinearRegression()
model.fit(df[["Year"]], df["Overall_Rate"])
r2 = r2_score(df["Overall_Rate"], model.predict(df[["Year"]]))

future = pd.DataFrame({"Year": [2025, 2026, 2027]})
future["Predicted_Rate"] = model.predict(future[["Year"]]).round(2)

print(f"  Trend        : {model.coef_[0]:+.3f} percentage points per year")
print(f"  R² score     : {r2:.2f} (a straight-line trend, so use it as a rough guide)")
for _, row in future.iterrows():
    print(f"  {int(row['Year'])} -> {row['Predicted_Rate']}%")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 5: Charts
# ══════════════════════════════════════════════════════════════════════════════
print_heading("STEP 5: CHARTS")
latest = df.iloc[-1]
latest_year = int(latest["Year"])

# Chart 1: overall trend + ML forecast
all_years = pd.DataFrame({"Year": range(df["Year"].min(), future["Year"].max() + 1)})
plt.figure(figsize=(12, 5))
plt.plot(df["Year"], overall, color="red", marker="o", linewidth=2, label="Actual")
plt.fill_between(df["Year"], overall, alpha=0.15, color="red")
plt.plot(all_years["Year"], model.predict(all_years[["Year"]]), color="gray",
         linestyle=":", linewidth=1.5, label="Linear trend (ML model)")
plt.plot(future["Year"], future["Predicted_Rate"], color="orange", marker="s",
         linestyle="--", linewidth=2, label="ML forecast")
for x, y in zip(df["Year"], overall):
    plt.text(x, y + 0.15, f"{y}%", ha="center", fontsize=7, fontweight="bold")
for x, y in zip(future["Year"], future["Predicted_Rate"]):
    plt.text(x, y + 0.15, f"{y}%", ha="center", fontsize=7, fontweight="bold", color="darkorange")
plt.title(f"India Unemployment Rate 2010-{latest_year} + ML Forecast (World Bank)")
plt.xticks(all_years["Year"], rotation=45)
plt.xlabel("Year")
plt.ylabel("Rate (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
save_chart("01_trend.png")

# Chart 2: male vs female
plt.figure(figsize=(12, 5))
plt.plot(df["Year"], df["Male_Rate"], color="steelblue", marker="o", linewidth=2, label="Male")
plt.plot(df["Year"], df["Female_Rate"], color="crimson", marker="o", linewidth=2, label="Female")
plt.fill_between(df["Year"], df["Male_Rate"], df["Female_Rate"], alpha=0.1, color="purple")
plt.title("India Unemployment: Male vs Female (World Bank)")
plt.xticks(df["Year"])
plt.xlabel("Year")
plt.ylabel("Rate (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
save_chart("02_gender.png")

# Chart 3: overall vs youth
plt.figure(figsize=(12, 5))
plt.plot(df["Year"], overall, color="green", marker="o", linewidth=2, label="Overall")
plt.plot(df["Year"], df["Youth_Rate"], color="red", marker="o", linewidth=2, label="Youth (15-24)")
plt.fill_between(df["Year"], overall, df["Youth_Rate"], alpha=0.1, color="orange")
plt.title("Overall vs Youth Unemployment in India (World Bank)")
plt.xticks(df["Year"])
plt.xlabel("Year")
plt.ylabel("Rate (%)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
save_chart("03_youth_vs_overall.png")

# Chart 4: all groups in the latest year
groups = pd.DataFrame({
    "Group": ["Overall", "Male", "Female", "Youth (15-24)"],
    "Rate": [latest["Overall_Rate"], latest["Male_Rate"], latest["Female_Rate"], latest["Youth_Rate"]],
})
plt.figure(figsize=(9, 5))
sns.barplot(data=groups, x="Group", y="Rate", hue="Group", legend=False,
            palette=["steelblue", "green", "crimson", "orange"])
for i, rate in enumerate(groups["Rate"]):
    plt.text(i, rate + 0.2, f"{rate}%", ha="center", fontsize=11, fontweight="bold")
plt.title(f"India Unemployment by Group - {latest_year} (World Bank)")
plt.xlabel("")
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
df["YoY_Change"] = overall.diff()
change = df["YoY_Change"].fillna(0)
plt.figure(figsize=(12, 5))
plt.bar(df["Year"], change, color=["green" if v < 0 else "red" for v in change], width=0.6)
plt.axhline(0, color="black", linewidth=0.8)
plt.title("Year-over-Year Change (Green = Improved, Red = Worsened)")
plt.xticks(df["Year"])
plt.xlabel("Year")
plt.ylabel("Change (percentage points)")
plt.grid(axis="y", linestyle="--", alpha=0.5)
save_chart("06_yoy_change.png")

# Chart 7: state-wise rates (PLFS 2023-24)
states = states.sort_values("Rate", ascending=False)
state_colors = ["#e74c3c" if r > 5 else "#e67e22" if r > 3 else "#27ae60" for r in states["Rate"]]
plt.figure(figsize=(13, 5))
bars = plt.bar(states["State"], states["Rate"], color=state_colors, width=0.6)
for bar, rate in zip(bars, states["Rate"]):
    plt.text(bar.get_x() + bar.get_width() / 2, rate + 0.15, f"{rate}%",
             ha="center", fontsize=9, fontweight="bold")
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
plt.figure(figsize=(9, 5))
bars = plt.barh(education["Education"], education["Rate"], height=0.55,
                color=["#27ae60", "#2ecc71", "#3498db", "#5dade2", "#e67e22", "#e74c3c", "#c0392b"])
for bar, rate in zip(bars, education["Rate"]):
    plt.text(rate + 0.2, bar.get_y() + bar.get_height() / 2, f"{rate}%",
             va="center", fontsize=12, fontweight="bold")
plt.axvline(PLFS_ALL_INDIA_RATE, color="gray", linestyle="--", linewidth=1,
            label=f"All India ({PLFS_ALL_INDIA_RATE}%)")
plt.title("Education Paradox - Graduates Face the Highest Unemployment (PLFS 2023-24)")
plt.xlim(0, education["Rate"].max() + 2)
plt.xlabel("Rate (%)")
plt.legend(loc="lower right")
plt.grid(axis="x", linestyle="--", alpha=0.5)
save_chart("08_education.png")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 6: Key insights (all calculated from the data above)
# ══════════════════════════════════════════════════════════════════════════════
print_heading("STEP 6: KEY INSIGHTS")

biggest_drop = df.loc[df["YoY_Change"].idxmin()]
youth_ratio = latest["Youth_Rate"] / latest["Overall_Rate"]

# first year from which women's rate stays below men's
women_lower = df["Female_Rate"] < df["Male_Rate"]
switch_year = next(int(year) for year, flag in zip(df["Year"], women_lower)
                   if flag and women_lower[df["Year"] >= year].all())

top_state, low_state = states.iloc[0], states.iloc[-1]
top_edu = education.loc[education["Rate"].idxmax()]
low_edu = education.loc[education["Rate"].idxmin()]

insights = [
    f"COVID shock: unemployment peaked at {overall.max()}% in {peak_year}",
    f"Recovery: it fell to {overall.min()}% by {lowest_years[0]}; the biggest one-year drop "
    f"was in {int(biggest_drop['Year'])} ({biggest_drop['YoY_Change']:.2f} points)",
    f"Youth (15-24) unemployment is {latest['Youth_Rate']}% in {latest_year}, "
    f"about {youth_ratio:.1f}x the overall rate",
    f"Women's rate was higher than men's until {switch_year - 1} and lower from {switch_year} "
    f"({latest_year}: {latest['Female_Rate']}% vs {latest['Male_Rate']}%)",
    f"{top_state['State']} ({top_state['Rate']}%) has about {top_state['Rate'] / low_state['Rate']:.1f}x "
    f"the unemployment of {low_state['State']} ({low_state['Rate']}%) - PLFS 2023-24",
    f"{top_edu['Education']}s face {top_edu['Rate']}% unemployment vs {low_edu['Rate']}% for "
    f"people who are {low_edu['Education'].lower()} - PLFS 2023-24",
    f"The long-term ML trend points to about {future['Predicted_Rate'].iloc[-1]}% by "
    f"{int(future['Year'].iloc[-1])} (R² {r2:.2f}, so a rough guide only)",
]
for number, text in enumerate(insights, start=1):
    print(f"  {number}. {text}")

print("\n  Data: World Bank Open Data + PLFS 2023-24 (MoSPI)")
print("  Author: Basavaraj Biradar")
