# =============================================================================
# Case Backlog Analyser
# Author: Abdulganiyu Akangbe
# Description: Identifies patterns in case escalations, applies RAG priority
#              logic, and surfaces which cases need immediate action.
# =============================================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# ── Visual style ──────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.titleweight': 'bold',
    'axes.titlesize': 13,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})

NAVY   = '#1B3A6B'
TEAL   = '#1A7A8A'
RED    = '#C0392B'
AMBER  = '#E67E22'
GREEN  = '#27AE60'
LGREY  = '#BDC3C7'

# =============================================================================
# 1. LOAD DATA
# =============================================================================

print("=" * 60)
print("CASE BACKLOG ANALYSER")
print("Abdulganiyu Akangbe | DWP Operational Delivery")
print("=" * 60)

# If running on Kaggle, update this path to your dataset location
df = pd.read_csv('data/case_escalations.csv', parse_dates=['date_opened', 'date_escalated'])

print(f"\nDataset loaded: {len(df)} cases")
print(f"Date range: {df['date_opened'].min().date()} to {df['date_escalated'].max().date()}")
print(f"\nColumns: {list(df.columns)}")
print(f"\nFirst 5 rows:")
df.head()

# =============================================================================
# 2. DATA CLEANING AND VALIDATION
# =============================================================================

print("\n" + "=" * 60)
print("DATA QUALITY CHECK")
print("=" * 60)

print(f"Missing values:\n{df.isnull().sum()}")
print(f"\nCase types: {df['case_type'].unique()}")
print(f"Priority levels: {df['priority'].unique()}")
print(f"Regions: {df['region'].unique()}")
print(f"Status values: {df['status'].unique()}")

# Flag any cases where days_open seems inconsistent
df['calculated_days'] = (df['date_escalated'] - df['date_opened']).dt.days
df['days_flag'] = abs(df['calculated_days'] - df['days_open']) > 1
flagged = df[df['days_flag']].shape[0]
print(f"\nDate consistency flags: {flagged} cases flagged for review")

# =============================================================================
# 3. RAG PRIORITY CLASSIFICATION
# =============================================================================

print("\n" + "=" * 60)
print("RAG PRIORITY CLASSIFICATION")
print("=" * 60)

def assign_rag(row):
    """
    Assign RAG status based on:
    - Priority level (High/Medium/Low)
    - Days open
    - Current status
    """
    if row['status'] == 'Open':
        if row['priority'] == 'High' or row['days_open'] >= 10:
            return 'RED'
        elif row['priority'] == 'Medium' or row['days_open'] >= 5:
            return 'AMBER'
        else:
            return 'GREEN'
    else:
        if row['resolution_time_days'] <= 2:
            return 'GREEN'
        elif row['resolution_time_days'] <= 5:
            return 'AMBER'
        else:
            return 'RED'

df['rag'] = df.apply(assign_rag, axis=1)

rag_counts = df['rag'].value_counts()
print(f"\nRAG Distribution:")
for status, count in rag_counts.items():
    pct = round(count / len(df) * 100, 1)
    print(f"  {status}: {count} cases ({pct}%)")

# Immediate action required
red_open = df[(df['rag'] == 'RED') & (df['status'] == 'Open')]
print(f"\nCases requiring IMMEDIATE ACTION: {len(red_open)}")
print(red_open[['case_id', 'case_type', 'priority', 'days_open', 'region']].to_string(index=False))

# =============================================================================
# 4. BACKLOG ANALYSIS
# =============================================================================

print("\n" + "=" * 60)
print("BACKLOG ANALYSIS")
print("=" * 60)

open_cases = df[df['status'] == 'Open']
resolved_cases = df[df['status'] == 'Resolved']

print(f"Total open cases: {len(open_cases)}")
print(f"Total resolved cases: {len(resolved_cases)}")
print(f"Resolution rate: {round(len(resolved_cases)/len(df)*100, 1)}%")
print(f"\nAverage days open (open cases): {round(open_cases['days_open'].mean(), 1)}")
print(f"Average resolution time (resolved): {round(resolved_cases['resolution_time_days'].mean(), 1)} days")

# Backlog by case type
backlog_by_type = open_cases.groupby('case_type').size().sort_values(ascending=False)
print(f"\nBacklog by case type:")
print(backlog_by_type.to_string())

# Backlog by region
backlog_by_region = open_cases.groupby('region').size().sort_values(ascending=False)
print(f"\nBacklog by region:")
print(backlog_by_region.to_string())

# =============================================================================
# 5. VISUALISATIONS
# =============================================================================

fig = plt.figure(figsize=(18, 14))
fig.suptitle('Case Backlog Analysis Dashboard', fontsize=16, fontweight='bold', color=NAVY, y=0.98)

# ── Chart 1: RAG Distribution ─────────────────────────────────────────────
ax1 = fig.add_subplot(3, 3, 1)
rag_order = ['RED', 'AMBER', 'GREEN']
rag_colors = [RED, AMBER, GREEN]
rag_vals = [df[df['rag'] == r].shape[0] for r in rag_order]
bars = ax1.bar(rag_order, rag_vals, color=rag_colors, width=0.5, edgecolor='white')
for bar, val in zip(bars, rag_vals):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
             str(val), ha='center', va='bottom', fontweight='bold', fontsize=10)
ax1.set_title('RAG Priority Distribution')
ax1.set_ylabel('Number of Cases')
ax1.set_ylim(0, max(rag_vals) * 1.2)

# ── Chart 2: Backlog by Case Type ─────────────────────────────────────────
ax2 = fig.add_subplot(3, 3, 2)
type_colors = [TEAL if t != 'UC Compliance' else NAVY for t in backlog_by_type.index]
bars2 = ax2.barh(backlog_by_type.index, backlog_by_type.values, color=type_colors, edgecolor='white')
for bar, val in zip(bars2, backlog_by_type.values):
    ax2.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
             str(val), va='center', fontsize=9)
ax2.set_title('Open Cases by Type')
ax2.set_xlabel('Number of Cases')

# ── Chart 3: Backlog by Region ────────────────────────────────────────────
ax3 = fig.add_subplot(3, 3, 3)
bars3 = ax3.bar(backlog_by_region.index, backlog_by_region.values,
                color=[NAVY, TEAL, TEAL, TEAL, TEAL][:len(backlog_by_region)], edgecolor='white')
for bar, val in zip(bars3, backlog_by_region.values):
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
             str(val), ha='center', va='bottom', fontsize=9, fontweight='bold')
ax3.set_title('Open Cases by Region')
ax3.set_ylabel('Number of Cases')
ax3.tick_params(axis='x', rotation=20)

# ── Chart 4: Days Open Distribution ──────────────────────────────────────
ax4 = fig.add_subplot(3, 3, 4)
ax4.hist(open_cases['days_open'], bins=8, color=TEAL, edgecolor='white', alpha=0.85)
ax4.axvline(open_cases['days_open'].mean(), color=RED, linestyle='--', linewidth=1.5,
            label=f"Mean: {round(open_cases['days_open'].mean(),1)} days")
ax4.set_title('Days Open Distribution')
ax4.set_xlabel('Days Open')
ax4.set_ylabel('Number of Cases')
ax4.legend(fontsize=9)

# ── Chart 5: Resolution Time by Priority ─────────────────────────────────
ax5 = fig.add_subplot(3, 3, 5)
res_by_priority = resolved_cases.groupby('priority')['resolution_time_days'].mean().reindex(['High','Medium','Low'])
priority_colors = [RED, AMBER, GREEN]
bars5 = ax5.bar(res_by_priority.index, res_by_priority.values,
                color=priority_colors, edgecolor='white', width=0.5)
for bar, val in zip(bars5, res_by_priority.values):
    ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f"{round(val,1)}d", ha='center', va='bottom', fontweight='bold', fontsize=10)
ax5.set_title('Avg Resolution Time by Priority')
ax5.set_ylabel('Days')
ax5.set_ylim(0, res_by_priority.max() * 1.3)

# ── Chart 6: Case Volume Over Time ───────────────────────────────────────
ax6 = fig.add_subplot(3, 3, 6)
df['month'] = df['date_opened'].dt.to_period('M').astype(str)
monthly = df.groupby(['month', 'status']).size().unstack(fill_value=0)
x = range(len(monthly))
width = 0.35
ax6.bar([i - width/2 for i in x], monthly.get('Open', [0]*len(monthly)),
        width=width, label='Open', color=RED, alpha=0.85, edgecolor='white')
ax6.bar([i + width/2 for i in x], monthly.get('Resolved', [0]*len(monthly)),
        width=width, label='Resolved', color=GREEN, alpha=0.85, edgecolor='white')
ax6.set_title('Monthly Case Volume')
ax6.set_xticks(list(x))
ax6.set_xticklabels(monthly.index, rotation=20, fontsize=8)
ax6.set_ylabel('Cases')
ax6.legend(fontsize=9)

# ── Chart 7: RAG by Region Heatmap ───────────────────────────────────────
ax7 = fig.add_subplot(3, 3, 7)
rag_region = df.groupby(['region', 'rag']).size().unstack(fill_value=0)
rag_region = rag_region.reindex(columns=['RED','AMBER','GREEN'], fill_value=0)
sns.heatmap(rag_region, annot=True, fmt='d', cmap='RdYlGn',
            ax=ax7, linewidths=0.5, cbar=False)
ax7.set_title('RAG Status by Region')
ax7.set_xlabel('')
ax7.set_ylabel('')

# ── Chart 8: Priority vs Days Open Scatter ────────────────────────────────
ax8 = fig.add_subplot(3, 3, 8)
color_map = {'High': RED, 'Medium': AMBER, 'Low': GREEN}
for priority, group in df.groupby('priority'):
    ax8.scatter(group.index, group['days_open'],
                color=color_map[priority], label=priority, alpha=0.7, s=40)
ax8.set_title('Days Open by Priority')
ax8.set_xlabel('Case Index')
ax8.set_ylabel('Days Open')
ax8.legend(fontsize=9)

# ── Chart 9: Outcome Breakdown ────────────────────────────────────────────
ax9 = fig.add_subplot(3, 3, 9)
outcome_counts = resolved_cases['outcome'].value_counts()
wedge_colors = [NAVY, TEAL, GREEN, AMBER, LGREY]
wedges, texts, autotexts = ax9.pie(
    outcome_counts.values,
    labels=outcome_counts.index,
    autopct='%1.0f%%',
    colors=wedge_colors[:len(outcome_counts)],
    startangle=90,
    wedgeprops={'edgecolor': 'white', 'linewidth': 1.5}
)
for text in texts: text.set_fontsize(8)
for autotext in autotexts: autotext.set_fontsize(8)
ax9.set_title('Resolved Case Outcomes')

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig('case_backlog_dashboard.png', dpi=150, bbox_inches='tight')
plt.show()
print("\nDashboard saved as case_backlog_dashboard.png")

# =============================================================================
# 6. PRIORITY ACTION LIST
# =============================================================================

print("\n" + "=" * 60)
print("PRIORITY ACTION LIST")
print("=" * 60)

print("\n RED — IMMEDIATE ACTION REQUIRED")
print("-" * 40)
red_cases = df[(df['rag'] == 'RED') & (df['status'] == 'Open')].sort_values('days_open', ascending=False)
print(red_cases[['case_id','case_type','priority','days_open','region','outcome']].to_string(index=False))

print("\n AMBER — REVIEW THIS WEEK")
print("-" * 40)
amber_cases = df[(df['rag'] == 'AMBER') & (df['status'] == 'Open')].sort_values('days_open', ascending=False)
print(amber_cases[['case_id','case_type','priority','days_open','region','outcome']].to_string(index=False))

print("\n GREEN — BATCH PROCESS / MONITOR")
print("-" * 40)
green_cases = df[(df['rag'] == 'GREEN') & (df['status'] == 'Open')]
print(green_cases[['case_id','case_type','priority','days_open','region','outcome']].to_string(index=False))

# =============================================================================
# 7. SUMMARY METRICS
# =============================================================================

print("\n" + "=" * 60)
print("SUMMARY METRICS")
print("=" * 60)

total = len(df)
red_count   = df[df['rag'] == 'RED'].shape[0]
amber_count = df[df['rag'] == 'AMBER'].shape[0]
green_count = df[df['rag'] == 'GREEN'].shape[0]
backlog_pct = round(len(open_cases) / total * 100, 1)
avg_res     = round(resolved_cases['resolution_time_days'].mean(), 1)

print(f"""
  Total cases analysed   : {total}
  RED (immediate action) : {red_count} ({round(red_count/total*100,1)}%)
  AMBER (review)         : {amber_count} ({round(amber_count/total*100,1)}%)
  GREEN (monitor/batch)  : {green_count} ({round(green_count/total*100,1)}%)
  Current backlog        : {len(open_cases)} open cases ({backlog_pct}%)
  Avg resolution time    : {avg_res} days
  Resolution rate        : {round(len(resolved_cases)/total*100,1)}%
""")

print("Analysis complete.")
