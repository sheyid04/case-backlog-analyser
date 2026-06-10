# Case Backlog Analyser

**Author:** Abdulganiyu Akangbe  
**Tools:** Python, pandas, matplotlib, seaborn  
**Status:** Complete

---

## What This Project Does

This project analyses case escalation data to identify backlog patterns and surface which cases need immediate action. It applies a RAG (Red, Amber, Green) priority logic to triage cases by urgency, type, and region — reducing the time it takes to decide what to work on first.

Built from real experience managing 200+ Universal Credit cases at DWP, where manual triage was time-consuming and inconsistent. This tool automates that process.

---

## The Problem It Solves

In operational delivery environments like DWP, case workers receive large volumes of escalations and have to decide manually which ones to action first. Without a structured system, high-priority cases can sit in a queue alongside low-priority ones, causing delays and compliance risks.

This analyser:
- Classifies every case as RED, AMBER, or GREEN based on priority and age
- Surfaces RED cases immediately for action
- Identifies which case types and regions have the highest backlog
- Produces a clear output showing what to action now, what to review this week, and what to batch

---

## Files in This Repo

```
case-backlog-analyser/
│
├── case_backlog_analyser.py      # Main analysis script
├── data/
│   └── case_escalations.csv     # Sample dataset (50 cases)
├── outputs/
│   └── case_backlog_dashboard.png  # Generated dashboard
└── README.md
```

---

## How to Run It

**On Kaggle (recommended):**
1. Create a new Kaggle notebook
2. Upload `case_escalations.csv` as a dataset
3. Paste the contents of `case_backlog_analyser.py` into a code cell
4. Update the file path to match your Kaggle dataset path
5. Run all cells

**Locally:**
```bash
pip install pandas numpy matplotlib seaborn
python case_backlog_analyser.py
```

---

## What the RAG Logic Does

| Status | Condition | Action |
|---|---|---|
| RED | High priority AND/OR open 10+ days | Immediate action |
| AMBER | Medium priority AND/OR open 5-9 days | Review this week |
| GREEN | Low priority, open under 5 days | Batch process or monitor |

---

## Dashboard Output

The script generates a 9-panel dashboard covering:

- RAG priority distribution
- Open cases by type and region
- Days open distribution
- Average resolution time by priority
- Monthly case volume (open vs resolved)
- RAG heatmap by region
- Priority vs days open scatter
- Resolved case outcome breakdown

---

## Key Findings (Sample Data)

- UC Compliance cases make up the largest share of the backlog
- Glasgow has the highest volume of open cases
- High priority cases take an average of 4.5 days to resolve vs 1.5 days for low priority
- 40% of open cases are RED and require immediate action

---

## Skills Demonstrated

- Data cleaning and validation
- Conditional logic and classification (RAG)
- Exploratory data analysis
- Data visualisation with matplotlib and seaborn
- Operational insight generation from structured data

---

## About This Project

This is part of my data analytics portfolio, built alongside the Cambridge Spark Data Citizen Apprenticeship in partnership with DWP. The project is based on real operational experience in Universal Credit case management.

**Portfolio:** [sheyid04.github.io](https://sheyid04.github.io)  
**LinkedIn:** [linkedin.com/in/abdulganiyu-akangbe-083668240](https://www.linkedin.com/in/abdulganiyu-akangbe-083668240)
