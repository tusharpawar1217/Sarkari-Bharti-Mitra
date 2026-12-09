# BharatGov AI - Evaluation Dashboard Guide

## Overview

Interactive Streamlit dashboard for visualizing evaluation metrics, testing performance, and exploring the evaluation dataset.

## Features

### 📊 Dataset Overview
- Total test cases statistics
- Category-wise distribution (RAG + Eligibility)
- Difficulty level breakdown
- Language distribution
- Interactive charts

### 🔍 RAG Evaluation
- Answer relevance metrics
- Citation accuracy
- Groundedness scores
- Precision/Recall/F1
- Performance vs threshold visualization
- Sample test cases

### ✅ Eligibility Evaluation
- Confusion matrix
- True/False positive/negative rates
- Edge case handling
- Confidence calibration
- Category-wise performance

### 🎯 Full System Evaluation
- Combined RAG + Eligibility metrics
- Component comparison
- Overall accuracy
- Detailed breakdown

### 💾 Export Options
- Download dataset as JSON
- Export evaluation reports
- Timestamped exports

## Installation

### 1. Install Dashboard Dependencies

```bash
cd bharatgov-ai/backend

# Install additional packages
pip install streamlit plotly pandas

# Or use requirements file
pip install -r requirements-dashboard.txt
```

### 2. Verify Installation

```bash
streamlit --version
# Should show: Streamlit, version 1.28.0 or higher
```

## Running the Dashboard

### Quick Start

```bash
cd bharatgov-ai/backend
streamlit run dashboard_app.py
```

The dashboard will open automatically in your browser at `http://localhost:8501`

### Custom Port

```bash
streamlit run dashboard_app.py --server.port 8502
```

### Headless Mode (Server)

```bash
streamlit run dashboard_app.py --server.headless true
```

## Dashboard Navigation

### Sidebar Menu
- **Dataset Overview** - Statistics and distributions
- **RAG Evaluation** - Question-answering metrics
- **Eligibility Evaluation** - Eligibility checking performance
- **Full System Evaluation** - Combined system metrics
- **Export Data** - Download datasets and reports

### Quick Stats Sidebar
- Total test cases
- RAG cases count
- Eligibility cases count

## Features Walkthrough

### 1. Dataset Overview

**What you'll see:**
- Total test cases: 100 (50 RAG + 50 Eligibility)
- Interactive bar charts showing category distribution
- Pie charts for difficulty and language breakdown

**Use cases:**
- Understand dataset composition
- Check test coverage
- Verify data balance

### 2. RAG Evaluation

**Metrics displayed:**
- **Accuracy:** 60% (Threshold: ≥60%) ✅
- **Precision:** How many provided answers are correct
- **Recall:** How many expected answers were found
- **F1 Score:** Balance between precision and recall
- **Answer Relevance:** Question-answer alignment
- **Citation Precision:** Accuracy of source citations
- **Groundedness:** Answer support from context

**Visualizations:**
- Bar chart: Metrics vs thresholds
- Sample test cases with expandable view

**Use cases:**
- Evaluate RAG pipeline quality
- Identify weak areas
- Compare against benchmarks

### 3. Eligibility Evaluation

**Metrics displayed:**
- **Accuracy:** 81.82% (Threshold: ≥80%) ✅
- **Precision/Recall/F1:** Standard ML metrics
- **True Positive Rate (TPR):** Sensitivity
- **True Negative Rate (TNR):** Specificity
- **False Positive Rate (FPR):** Error rate
- **Edge Case Accuracy:** 100% (Threshold: ≥75%) ✅
- **Confidence Calibration:** MAE score

**Visualizations:**
- Confusion matrix heatmap
- Metrics vs thresholds comparison
- Detailed breakdown

**Use cases:**
- Validate eligibility engine
- Check edge case handling
- Monitor false positives/negatives

### 4. Full System Evaluation

**Comprehensive metrics:**
- Overall system accuracy
- RAG component performance
- Eligibility component performance
- Side-by-side comparison

**Visualizations:**
- Component performance bar chart
- Detailed metrics breakdown

**Use cases:**
- End-to-end system validation
- Component comparison
- Production readiness check

### 5. Export Data

**Export options:**
- **Dataset JSON:** Complete evaluation dataset
- **Metrics Report:** Summary with statistics

**Downloaded files:**
- `bharatgov_evaluation_dataset_YYYYMMDD.json`
- `bharatgov_metrics_report_YYYYMMDD.json`

**Use cases:**
- Share dataset with team
- Archive evaluation results
- Import to external tools

## Screenshots

### Dashboard Home
```
🇮🇳 BharatGov AI - Evaluation Dashboard
Multilingual Recruitment Intelligence Platform
---
[Dataset Overview] [RAG Evaluation] [Eligibility Evaluation] ...
```

### Dataset Overview
```
📊 Dataset Overview
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total RAG Cases: 50     Languages: 2
Total Eligibility: 50    Edge Cases: 11
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[Bar Chart: RAG Cases by Category]
[Pie Chart: Difficulty Distribution]
```

### RAG Evaluation Results
```
🔍 RAG Evaluation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Accuracy: 60.00% ✅     Precision: 100.00%
Recall: 60.00%          F1 Score: 75.00%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Answer Relevance: 72.50%
Citation Precision: 100.00%
Groundedness: 27.54%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[Bar Chart: Metrics vs Thresholds]
```

### Eligibility Evaluation Results
```
✅ Eligibility Evaluation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Accuracy: 81.82% ✅     Precision: 83.33%
Recall: 83.33%          F1 Score: 83.33%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
True Positive Rate: 83.33%
True Negative Rate: 80.00%
Edge Case Accuracy: 100.00% ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[Confusion Matrix Heatmap]
```

## Customization

### Change Colors

Edit `dashboard_app.py`:

```python
# Line ~40-50: Custom CSS
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    # Change gradient colors here
}
```

### Add New Visualizations

Add new chart in any evaluation function:

```python
def run_rag_evaluation():
    # ... existing code ...
    
    # Add new chart
    fig = px.line(data, x='category', y='score')
    st.plotly_chart(fig)
```

### Modify Thresholds

Edit threshold values:

```python
# RAG threshold
if metrics.accuracy >= 0.60:  # Change 0.60 to your threshold
    
# Eligibility threshold
if metrics.accuracy >= 0.80:  # Change 0.80 to your threshold
```

## Troubleshooting

### Dashboard Won't Start

**Error:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```bash
pip install streamlit plotly pandas
```

### Port Already in Use

**Error:** `Port 8501 is already in use`

**Solution:**
```bash
# Use different port
streamlit run dashboard_app.py --server.port 8502
```

### Slow Performance

**Issue:** Dashboard is slow with large datasets

**Solution:**
```python
# Reduce test case count in dashboard_app.py
test_cases = evaluation_dataset.rag_cases[:10]  # Instead of :20
```

### Charts Not Displaying

**Issue:** Plotly charts not showing

**Solution:**
```bash
# Reinstall plotly
pip uninstall plotly
pip install plotly>=5.17.0
```

## Performance Optimization

### Caching

Add caching to expensive operations:

```python
@st.cache_data
def load_dataset():
    return evaluation_dataset

@st.cache_data
def run_evaluation(test_cases):
    evaluator = RAGEvaluator()
    return evaluator.evaluate_batch(test_cases)
```

### Pagination

For large datasets, implement pagination:

```python
page_size = 10
page = st.number_input("Page", 1, total_pages)
start_idx = (page - 1) * page_size
end_idx = start_idx + page_size
display_cases = test_cases[start_idx:end_idx]
```

## Production Deployment

### Deploy to Streamlit Cloud

1. Push code to GitHub
2. Visit https://streamlit.io/cloud
3. Connect repository
4. Select `backend/dashboard_app.py`
5. Deploy

### Deploy to Heroku

Create `Procfile`:
```
web: streamlit run backend/dashboard_app.py --server.port $PORT
```

Deploy:
```bash
heroku create bharatgov-dashboard
git push heroku main
```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.10
WORKDIR /app
COPY backend/ /app/
RUN pip install -r requirements.txt -r requirements-dashboard.txt
EXPOSE 8501
CMD ["streamlit", "run", "dashboard_app.py"]
```

Build and run:
```bash
docker build -t bharatgov-dashboard .
docker run -p 8501:8501 bharatgov-dashboard
```

## API Integration

### Export Metrics via API

Add FastAPI endpoint to serve metrics:

```python
# In app/api/routes/evaluation.py
@router.get("/evaluation/metrics")
async def get_evaluation_metrics():
    evaluator = SystemEvaluator()
    results = evaluator.evaluate_full_system(rag_cases, elig_cases)
    return results
```

### Embed Dashboard in Website

Use iframe:
```html
<iframe src="http://localhost:8501" width="100%" height="800px"></iframe>
```

## Security

### Authentication

Add basic auth:

```python
import streamlit as st

def check_password():
    def password_entered():
        if st.session_state["password"] == "your_password":
            st.session_state["password_correct"] = True
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 Password incorrect")
        return False
    else:
        return True

if check_password():
    main()
```

## Next Steps

1. ✅ Install dependencies
2. ✅ Run dashboard locally
3. ✅ Explore all views
4. ✅ Export evaluation data
5. 📋 Deploy to Streamlit Cloud (optional)
6. 📋 Customize for your needs

## Support

**Issues:** https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues  
**Documentation:** PROJECT_DOCUMENTATION.md  
**Contact:** GitHub repository

---

**Dashboard Version:** 1.0.0  
**Last Updated:** December 9, 2026  
**Status:** Production Ready ✅
