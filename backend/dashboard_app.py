"""
BharatGov AI - Evaluation Dashboard

Streamlit dashboard for visualizing evaluation metrics and testing the system.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json

# Import evaluation modules
from app.evaluation.dataset import evaluation_dataset
from app.evaluation.evaluator import RAGEvaluator, EligibilityEvaluator, SystemEvaluator
from app.evaluation.metrics import calculate_precision_recall_f1, calculate_accuracy

# Page configuration
st.set_page_config(
    page_title="BharatGov AI - Evaluation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #1E40AF;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #64748B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
    }
    .metric-label {
        font-size: 1rem;
        opacity: 0.9;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 1.2rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


def show_header():
    """Display dashboard header."""
    st.markdown('<div class="main-header">🇮🇳 BharatGov AI - Evaluation Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multilingual Recruitment Intelligence Platform</div>', unsafe_allow_html=True)
    st.markdown("---")


def show_dataset_overview():
    """Display dataset overview statistics."""
    st.header("📊 Dataset Overview")
    
    stats = evaluation_dataset.get_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total RAG Cases", stats['total_rag_cases'], help="Question-Answer test cases")
    
    with col2:
        st.metric("Total Eligibility Cases", stats['total_eligibility_cases'], help="Eligibility checking scenarios")
    
    with col3:
        st.metric("Languages", "2", help="English + Hindi")
    
    with col4:
        st.metric("Edge Cases", stats['eligibility_edge_cases'], help="Borderline/complex scenarios")
    
    st.markdown("---")
    
    # Dataset breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("RAG Cases by Category")
        rag_df = pd.DataFrame(list(stats['rag_by_category'].items()), columns=['Category', 'Count'])
        fig = px.bar(rag_df, x='Category', y='Count', color='Category',
                     title='RAG Test Cases Distribution',
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        # Difficulty breakdown
        st.subheader("RAG Cases by Difficulty")
        diff_df = pd.DataFrame(list(stats['rag_by_difficulty'].items()), columns=['Difficulty', 'Count'])
        fig2 = px.pie(diff_df, values='Count', names='Difficulty',
                      title='Difficulty Distribution',
                      color_discrete_sequence=['#10B981', '#F59E0B', '#EF4444'])
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        st.subheader("Eligibility Cases by Category")
        elig_df = pd.DataFrame(list(stats['eligibility_by_category'].items()), columns=['Category', 'Count'])
        fig3 = px.bar(elig_df, x='Category', y='Count', color='Category',
                      title='Eligibility Test Cases Distribution',
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig3.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig3, use_container_width=True)
        
        # Language breakdown
        st.subheader("RAG Cases by Language")
        lang_df = pd.DataFrame(list(stats['rag_by_language'].items()), columns=['Language', 'Count'])
        fig4 = px.pie(lang_df, values='Count', names='Language',
                      title='Language Distribution',
                      color_discrete_sequence=['#3B82F6', '#F97316'])
        st.plotly_chart(fig4, use_container_width=True)


def run_rag_evaluation():
    """Run and display RAG evaluation results."""
    st.header("🔍 RAG Evaluation")
    
    with st.spinner("Evaluating RAG system..."):
        evaluator = RAGEvaluator()
        
        # Get test cases
        test_cases = []
        for case in evaluation_dataset.rag_cases[:20]:  # Evaluate first 20 for demo
            test_cases.append({
                "question": case.question,
                "predicted_answer": case.predicted_answer,
                "ground_truth_answer": case.ground_truth_answer,
                "retrieved_context": case.retrieved_context,
                "predicted_citations": case.predicted_citations,
                "ground_truth_citations": case.ground_truth_citations
            })
        
        # Run evaluation
        metrics = evaluator.evaluate_batch(test_cases)
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Accuracy", f"{metrics.accuracy:.2%}", 
                  delta="✅ Pass" if metrics.accuracy >= 0.60 else "❌ Fail",
                  help="Threshold: ≥60%")
    
    with col2:
        st.metric("Precision", f"{metrics.precision:.2%}",
                  help="% of provided answers that are correct")
    
    with col3:
        st.metric("Recall", f"{metrics.recall:.2%}",
                  help="% of expected answers that were found")
    
    with col4:
        st.metric("F1 Score", f"{metrics.f1_score:.2%}",
                  help="Harmonic mean of precision and recall")
    
    st.markdown("---")
    
    # RAG-specific metrics
    st.subheader("RAG-Specific Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Answer Relevance", f"{metrics.answer_relevance:.2%}",
                  help="How relevant the answer is to the question")
    
    with col2:
        st.metric("Citation Precision", f"{metrics.citation_precision:.2%}",
                  help="% of provided citations that are correct")
    
    with col3:
        st.metric("Groundedness", f"{metrics.groundedness:.2%}",
                  help="How well answer is supported by context")
    
    # Visualizations
    st.markdown("---")
    st.subheader("Performance Visualization")
    
    # Metrics comparison
    metrics_data = {
        'Metric': ['Accuracy', 'Precision', 'Recall', 'F1 Score', 'Answer Relevance', 'Citation Precision', 'Groundedness'],
        'Value': [metrics.accuracy, metrics.precision, metrics.recall, metrics.f1_score, 
                 metrics.answer_relevance, metrics.citation_precision, metrics.groundedness],
        'Threshold': [0.60, 0.70, 0.60, 0.65, 0.70, 0.80, 0.70]
    }
    
    df = pd.DataFrame(metrics_data)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(name='Actual', x=df['Metric'], y=df['Value'], marker_color='#3B82F6'))
    fig.add_trace(go.Scatter(name='Threshold', x=df['Metric'], y=df['Threshold'], 
                            mode='lines+markers', marker_color='#EF4444', line=dict(dash='dash')))
    fig.update_layout(title='RAG Metrics vs Thresholds', height=400, barmode='group')
    st.plotly_chart(fig, use_container_width=True)
    
    # Sample results
    with st.expander("📋 View Sample Test Cases"):
        for i, case in enumerate(test_cases[:5], 1):
            st.markdown(f"**Case {i}:** {case['question']}")
            st.markdown(f"- **Predicted:** {case['predicted_answer']}")
            st.markdown(f"- **Expected:** {case['ground_truth_answer']}")
            st.markdown(f"- **Citations:** {', '.join(case['predicted_citations'])}")
            st.markdown("---")


def run_eligibility_evaluation():
    """Run and display eligibility evaluation results."""
    st.header("✅ Eligibility Evaluation")
    
    with st.spinner("Evaluating eligibility system..."):
        evaluator = EligibilityEvaluator()
        
        # Get test cases
        test_cases = []
        for case in evaluation_dataset.eligibility_cases[:30]:  # Evaluate first 30
            test_cases.append({
                "predicted_eligible": case.predicted_eligible,
                "ground_truth_eligible": case.ground_truth_eligible,
                "predicted_confidence": case.predicted_confidence,
                "is_edge_case": case.is_edge_case
            })
        
        # Run evaluation
        metrics = evaluator.evaluate_batch(test_cases)
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Accuracy", f"{metrics.accuracy:.2%}",
                  delta="✅ Pass" if metrics.accuracy >= 0.80 else "❌ Fail",
                  help="Threshold: ≥80%")
    
    with col2:
        st.metric("Precision", f"{metrics.precision:.2%}",
                  help="% of predicted eligible that are correct")
    
    with col3:
        st.metric("Recall", f"{metrics.recall:.2%}",
                  help="% of actual eligible that were found")
    
    with col4:
        st.metric("F1 Score", f"{metrics.f1_score:.2%}",
                  help="Harmonic mean of precision and recall")
    
    st.markdown("---")
    
    # Eligibility-specific metrics
    st.subheader("Eligibility-Specific Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("True Positive Rate", f"{metrics.true_positive_rate:.2%}",
                  help="Sensitivity: Correctly identified eligible")
    
    with col2:
        st.metric("True Negative Rate", f"{metrics.true_negative_rate:.2%}",
                  help="Specificity: Correctly identified non-eligible")
    
    with col3:
        st.metric("False Positive Rate", f"{metrics.false_positive_rate:.2%}",
                  help="Incorrectly marked as eligible")
    
    with col4:
        st.metric("Edge Case Accuracy", f"{metrics.edge_case_accuracy:.2%}",
                  delta="✅ Pass" if metrics.edge_case_accuracy >= 0.75 else "❌ Fail",
                  help="Threshold: ≥75%")
    
    # Confusion Matrix
    st.markdown("---")
    st.subheader("Confusion Matrix")
    
    confusion_data = {
        'Predicted Eligible': [metrics.true_positives, metrics.false_positives],
        'Predicted Not Eligible': [metrics.false_negatives, metrics.true_negatives]
    }
    
    confusion_df = pd.DataFrame(confusion_data, index=['Actually Eligible', 'Actually Not Eligible'])
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig = go.Figure(data=go.Heatmap(
            z=[[metrics.true_positives, metrics.false_negatives],
               [metrics.false_positives, metrics.true_negatives]],
            x=['Predicted Eligible', 'Predicted Not Eligible'],
            y=['Actually Eligible', 'Actually Not Eligible'],
            colorscale='Blues',
            text=[[metrics.true_positives, metrics.false_negatives],
                  [metrics.false_positives, metrics.true_negatives]],
            texttemplate='%{text}',
            textfont={"size": 20}
        ))
        fig.update_layout(title='Confusion Matrix', height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**Interpretation:**")
        st.markdown(f"✅ **True Positives:** {metrics.true_positives}")
        st.markdown(f"✅ **True Negatives:** {metrics.true_negatives}")
        st.markdown(f"⚠️ **False Positives:** {metrics.false_positives}")
        st.markdown(f"⚠️ **False Negatives:** {metrics.false_negatives}")
        st.markdown(f"\n**Confidence Calibration:**")
        st.markdown(f"MAE: {metrics.confidence_calibration_mae:.4f}")
        st.markdown("(Lower is better, 0 = perfect)")
    
    # Metrics comparison
    st.markdown("---")
    st.subheader("Performance Visualization")
    
    metrics_data = {
        'Metric': ['Accuracy', 'Precision', 'Recall', 'F1 Score', 'TPR', 'TNR', 'Edge Case Accuracy'],
        'Value': [metrics.accuracy, metrics.precision, metrics.recall, metrics.f1_score,
                 metrics.true_positive_rate, metrics.true_negative_rate, metrics.edge_case_accuracy],
        'Threshold': [0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.75]
    }
    
    df = pd.DataFrame(metrics_data)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(name='Actual', x=df['Metric'], y=df['Value'], marker_color='#10B981'))
    fig.add_trace(go.Scatter(name='Threshold', x=df['Metric'], y=df['Threshold'],
                            mode='lines+markers', marker_color='#EF4444', line=dict(dash='dash')))
    fig.update_layout(title='Eligibility Metrics vs Thresholds', height=400, barmode='group')
    st.plotly_chart(fig, use_container_width=True)


def show_system_evaluation():
    """Run and display full system evaluation."""
    st.header("🎯 Full System Evaluation")
    
    with st.spinner("Running comprehensive system evaluation..."):
        evaluator = SystemEvaluator()
        
        # RAG test cases (first 10)
        rag_cases = []
        for case in evaluation_dataset.rag_cases[:10]:
            rag_cases.append({
                "question": case.question,
                "predicted_answer": case.predicted_answer,
                "ground_truth_answer": case.ground_truth_answer,
                "retrieved_context": case.retrieved_context,
                "predicted_citations": case.predicted_citations,
                "ground_truth_citations": case.ground_truth_citations
            })
        
        # Eligibility test cases (first 15)
        elig_cases = []
        for case in evaluation_dataset.eligibility_cases[:15]:
            elig_cases.append({
                "predicted_eligible": case.predicted_eligible,
                "ground_truth_eligible": case.ground_truth_eligible,
                "predicted_confidence": case.predicted_confidence,
                "is_edge_case": case.is_edge_case
            })
        
        # Run evaluation
        results = evaluator.evaluate_full_system(rag_cases, elig_cases)
    
    # Overall metrics
    st.subheader("📊 Overall System Performance")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Overall Accuracy", f"{results['summary']['overall_accuracy']:.2%}",
                  help="Combined RAG + Eligibility accuracy")
    
    with col2:
        st.metric("RAG Accuracy", f"{results['summary']['rag_accuracy']:.2%}",
                  help="Question answering accuracy")
    
    with col3:
        st.metric("Eligibility Accuracy", f"{results['summary']['eligibility_accuracy']:.2%}",
                  help="Eligibility checking accuracy")
    
    # Component breakdown
    st.markdown("---")
    st.subheader("Component Breakdown")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # RAG metrics
        st.markdown("**RAG Component:**")
        rag_metrics = results['rag_metrics']
        st.write(f"- Accuracy: {rag_metrics['accuracy']:.2%}")
        st.write(f"- Precision: {rag_metrics['precision']:.2%}")
        st.write(f"- Recall: {rag_metrics['recall']:.2%}")
        st.write(f"- F1 Score: {rag_metrics['f1_score']:.2%}")
        st.write(f"- Answer Relevance: {rag_metrics['answer_relevance']:.2%}")
    
    with col2:
        # Eligibility metrics
        st.markdown("**Eligibility Component:**")
        elig_metrics = results['eligibility_metrics']
        st.write(f"- Accuracy: {elig_metrics['accuracy']:.2%}")
        st.write(f"- Precision: {elig_metrics['precision']:.2%}")
        st.write(f"- Recall: {elig_metrics['recall']:.2%}")
        st.write(f"- F1 Score: {elig_metrics['f1_score']:.2%}")
        st.write(f"- Edge Case Accuracy: {elig_metrics['edge_case_accuracy']:.2%}")
    
    # Visualization
    st.markdown("---")
    st.subheader("System Performance Comparison")
    
    comparison_data = {
        'Component': ['RAG', 'Eligibility', 'Overall'],
        'Accuracy': [results['summary']['rag_accuracy'], 
                    results['summary']['eligibility_accuracy'],
                    results['summary']['overall_accuracy']]
    }
    
    df = pd.DataFrame(comparison_data)
    
    fig = px.bar(df, x='Component', y='Accuracy', 
                 color='Component',
                 title='System Component Performance',
                 color_discrete_sequence=['#3B82F6', '#10B981', '#8B5CF6'])
    fig.update_layout(showlegend=False, height=400)
    fig.update_yaxes(range=[0, 1])
    st.plotly_chart(fig, use_container_width=True)


def show_export_options():
    """Display export options for evaluation data."""
    st.header("💾 Export Evaluation Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Export Dataset")
        
        if st.button("📥 Export to JSON", key="export_dataset"):
            filepath = "evaluation_dataset.json"
            evaluation_dataset.export_to_json(filepath)
            st.success(f"Dataset exported to {filepath}")
            
            with open(filepath, 'r', encoding='utf-8') as f:
                data = f.read()
            
            st.download_button(
                label="Download Dataset JSON",
                data=data,
                file_name=f"bharatgov_evaluation_dataset_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
    
    with col2:
        st.subheader("Export Results")
        
        if st.button("📊 Export Metrics Report", key="export_metrics"):
            stats = evaluation_dataset.get_statistics()
            
            report = {
                "generated_at": datetime.now().isoformat(),
                "dataset_statistics": stats,
                "evaluation_summary": {
                    "rag_accuracy_threshold": "≥60%",
                    "eligibility_accuracy_threshold": "≥80%",
                    "edge_case_threshold": "≥75%"
                }
            }
            
            report_json = json.dumps(report, indent=2, ensure_ascii=False)
            
            st.download_button(
                label="Download Metrics Report",
                data=report_json,
                file_name=f"bharatgov_metrics_report_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
            
            st.success("Report generated successfully!")


def main():
    """Main dashboard application."""
    show_header()
    
    # Sidebar
    st.sidebar.title("📋 Navigation")
    page = st.sidebar.radio(
        "Select View",
        ["Dataset Overview", "RAG Evaluation", "Eligibility Evaluation", 
         "Full System Evaluation", "Export Data"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Project Info")
    st.sidebar.markdown("**BharatGov AI**")
    st.sidebar.markdown("Version: 1.0.0")
    st.sidebar.markdown("Phase: 4 (Evaluation)")
    st.sidebar.markdown("Status: 79% Complete")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📈 Quick Stats")
    stats = evaluation_dataset.get_statistics()
    st.sidebar.metric("Total Test Cases", stats['total_rag_cases'] + stats['total_eligibility_cases'])
    st.sidebar.metric("RAG Cases", stats['total_rag_cases'])
    st.sidebar.metric("Eligibility Cases", stats['total_eligibility_cases'])
    
    # Main content
    if page == "Dataset Overview":
        show_dataset_overview()
    elif page == "RAG Evaluation":
        run_rag_evaluation()
    elif page == "Eligibility Evaluation":
        run_eligibility_evaluation()
    elif page == "Full System Evaluation":
        show_system_evaluation()
    elif page == "Export Data":
        show_export_options()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #64748B;'>"
        "BharatGov AI - Sarkari Bharti Mitra | "
        "<a href='https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra' target='_blank'>GitHub</a> | "
        "Built with ❤️ for Indian Job Seekers"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
