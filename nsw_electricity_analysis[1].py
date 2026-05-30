# ============================================================
# NSW Electricity Market — Crisis & Recovery Analysis
# Author: Karma Yangden
# Data Source: AEMO Aggregated Price and Demand Data
# Tools: Python, Pandas, Matplotlib
# ============================================================

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import glob
import warnings
warnings.filterwarnings('ignore')

# ── Colour Palette ─────────────────────────────────────────────────────────────
BLUE   = '#1F5C8B'
RED    = '#E74C3C'
ORANGE = '#E67E22'
GREEN  = '#27AE60'
GRAY   = '#7F8C8D'

plt.rcParams.update({
    'font.family': 'sans-serif',
    'axes.facecolor': '#FAFAFA',
    'figure.facecolor': 'white',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.color': '#E0E0E0',
    'grid.linewidth': 0.8,
})

# ── Load Data ──────────────────────────────────────────────────────────────────
# Place all 24 CSV files (NSW 2022 and 2023) in the same folder as this script
print("Loading data...")
files = sorted(glob.glob('PRICE_AND_DEMAND_2022*.csv') +
               glob.glob('PRICE_AND_DEMAND_2023*.csv'))

if not files:
    print("ERROR: No CSV files found! Make sure AEMO CSV files are in the same folder.")
    exit()

dfs = [pd.read_csv(f) for f in files]
df = pd.concat(dfs, ignore_index=True)
df['SETTLEMENTDATE'] = pd.to_datetime(df['SETTLEMENTDATE'])
df = df.sort_values('SETTLEMENTDATE').reset_index(drop=True)

# Feature engineering
df['year']       = df['SETTLEMENTDATE'].dt.year
df['month']      = df['SETTLEMENTDATE'].dt.month
df['month_name'] = df['SETTLEMENTDATE'].dt.strftime('%b')
df['hour']       = df['SETTLEMENTDATE'].dt.hour
df['year_month'] = df['SETTLEMENTDATE'].dt.to_period('M').astype(str)

print(f"Loaded {len(df):,} rows | {df['SETTLEMENTDATE'].min().date()} to {df['SETTLEMENTDATE'].max().date()}")
print(f"2022 avg price: ${df[df['year']==2022]['RRP'].mean():.2f}/MWh")
print(f"2023 avg price: ${df[df['year']==2023]['RRP'].mean():.2f}/MWh")
print(f"June 2022 avg price: ${df[(df['year']==2022)&(df['month']==6)]['RRP'].mean():.2f}/MWh")

months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

# ── Chart 1: Monthly avg price — Crisis vs Recovery ────────────────────────────
print("\nGenerating Chart 1: Monthly price trend...")
monthly = df.groupby(['year','month','month_name'])['RRP'].mean().reset_index()
m22 = monthly[monthly['year']==2022].sort_values('month')
m23 = monthly[monthly['year']==2023].sort_values('month')

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(12)
ax.plot(x, m22['RRP'].values, color=RED, linewidth=2.5, marker='o', markersize=7,
        label='2022 (Crisis Year)', zorder=5)
ax.plot(x, m23['RRP'].values, color=BLUE, linewidth=2.5, marker='o', markersize=7,
        label='2023 (Recovery Year)', zorder=5)
ax.fill_between(x, m22['RRP'].values, m23['RRP'].values, alpha=0.1, color=RED)
ax.axvspan(4.5, 5.5, alpha=0.15, color=RED, label='Market Suspension (Jun 2022)')

june_val = m22[m22['month']==6]['RRP'].values[0]
ax.annotate(f'Crisis Peak\n${june_val:.0f}/MWh',
            xy=(5, june_val), xytext=(6.5, june_val + 60),
            fontsize=9, color=RED, fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=RED, lw=1.5))

ax.set_xticks(x)
ax.set_xticklabels(months)
ax.set_ylabel('Average Electricity Price ($/MWh)')
ax.set_title('NSW Electricity Prices: 2022 Crisis vs 2023 Recovery', fontsize=14, fontweight='bold')
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig('chart1_crisis_vs_recovery.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: chart1_crisis_vs_recovery.png")

# ── Chart 2: Price distribution ────────────────────────────────────────────────
print("Generating Chart 2: Price distribution...")
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for i, (year, color) in enumerate([(2022, RED), (2023, BLUE)]):
    data = df[(df['year']==year) & (df['RRP'] <= 1000) & (df['RRP'] >= -100)]['RRP']
    axes[i].hist(data, bins=80, color=color, alpha=0.8, edgecolor='white', linewidth=0.3)
    axes[i].axvline(data.mean(), color='black', linestyle='--', linewidth=1.5,
                    label=f'Mean: ${data.mean():.0f}')
    axes[i].axvline(300, color=ORANGE, linestyle='--', linewidth=1.5,
                    label='$300 cap threshold')
    axes[i].set_xlabel('Price ($/MWh)')
    axes[i].set_ylabel('Frequency')
    axes[i].set_title(f'{year} Price Distribution', fontsize=13, fontweight='bold')
    axes[i].legend(fontsize=9)
plt.suptitle('Price Distribution: 2022 vs 2023', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('chart2_price_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: chart2_price_distribution.png")

# ── Chart 3: Hourly price pattern ──────────────────────────────────────────────
print("Generating Chart 3: Hourly price pattern...")
hourly = df.groupby(['year','hour'])['RRP'].mean().reset_index()
h22 = hourly[hourly['year']==2022]
h23 = hourly[hourly['year']==2023]

fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(h22['hour'], h22['RRP'], color=RED, linewidth=2.5, marker='o', markersize=5, label='2022')
ax.plot(h23['hour'], h23['RRP'], color=BLUE, linewidth=2.5, marker='o', markersize=5, label='2023')
ax.fill_between(h22['hour'], h22['RRP'], alpha=0.08, color=RED)
ax.fill_between(h23['hour'], h23['RRP'], alpha=0.08, color=BLUE)
ax.axvspan(7, 9, alpha=0.1, color=ORANGE, label='Morning peak (7-9am)')
ax.axvspan(17, 20, alpha=0.1, color=GREEN, label='Evening peak (5-8pm)')
ax.set_xlabel('Hour of Day')
ax.set_ylabel('Average Price ($/MWh)')
ax.set_title('Average Electricity Price by Hour of Day', fontsize=14, fontweight='bold')
ax.set_xticks(range(0, 24, 2))
ax.set_xticklabels([f'{h:02d}:00' for h in range(0, 24, 2)], rotation=45)
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig('chart3_hourly_price.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: chart3_hourly_price.png")

# ── Chart 4: Monthly demand ─────────────────────────────────────────────────────
print("Generating Chart 4: Monthly demand...")
dem = df.groupby(['year','month','month_name'])['TOTALDEMAND'].mean().reset_index()
d22 = dem[dem['year']==2022].sort_values('month')
d23 = dem[dem['year']==2023].sort_values('month')

fig, ax = plt.subplots(figsize=(12, 5))
x = np.arange(12)
ax.bar(x - 0.2, d22['TOTALDEMAND'].values, width=0.38, color=RED, alpha=0.85, label='2022')
ax.bar(x + 0.2, d23['TOTALDEMAND'].values, width=0.38, color=BLUE, alpha=0.85, label='2023')
ax.set_xticks(x)
ax.set_xticklabels(months)
ax.set_ylabel('Average Demand (MW)')
ax.set_title('Monthly Average Electricity Demand: 2022 vs 2023', fontsize=14, fontweight='bold')
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig('chart4_demand.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: chart4_demand.png")

# ── Chart 5: Negative prices ────────────────────────────────────────────────────
print("Generating Chart 5: Negative prices...")
neg = df[df['RRP'] < 0].copy()
neg_monthly = neg.groupby('year_month').size().reset_index(name='negative_count')

fig, ax = plt.subplots(figsize=(12, 5))
colors_bar = [RED if '2022' in ym else BLUE for ym in neg_monthly['year_month']]
ax.bar(range(len(neg_monthly)), neg_monthly['negative_count'], color=colors_bar, alpha=0.85)
ax.set_xticks(range(len(neg_monthly)))
ax.set_xticklabels(neg_monthly['year_month'], rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Number of 5-min intervals with negative price')
ax.set_title('Negative Electricity Prices by Month\n(Indicates Renewable Energy Surplus)',
             fontsize=14, fontweight='bold')
red_patch = mpatches.Patch(color=RED, alpha=0.85, label='2022')
blue_patch = mpatches.Patch(color=BLUE, alpha=0.85, label='2023')
ax.legend(handles=[red_patch, blue_patch], fontsize=10)
plt.tight_layout()
plt.savefig('chart5_negative_prices.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: chart5_negative_prices.png")

# ── Chart 6: Price volatility ───────────────────────────────────────────────────
print("Generating Chart 6: Price volatility...")
vol = df.groupby(['year','month','month_name'])['RRP'].std().reset_index()
v22 = vol[vol['year']==2022].sort_values('month')
v23 = vol[vol['year']==2023].sort_values('month')

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(range(12), v22['RRP'].values, color=RED, linewidth=2.5, marker='o',
        markersize=7, label='2022 Volatility')
ax.plot(range(12), v23['RRP'].values, color=BLUE, linewidth=2.5, marker='o',
        markersize=7, label='2023 Volatility')
ax.fill_between(range(12), v22['RRP'].values, v23['RRP'].values, alpha=0.1, color=RED)
ax.set_xticks(range(12))
ax.set_xticklabels(months)
ax.set_ylabel('Price Volatility (Std Dev $/MWh)')
ax.set_title('Price Volatility by Month: 2022 vs 2023', fontsize=14, fontweight='bold')
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig('chart6_volatility.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: chart6_volatility.png")

print("\n✅ All 6 charts generated successfully!")
print("Files saved: chart1 through chart6 as PNG images")
