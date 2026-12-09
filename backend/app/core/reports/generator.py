"""
BharatGov AI - Main Report Generator

Unified interface for generating eligibility reports in multiple formats.
"""

from typing import List, Dict, Optional, Any
from datetime import datetime, date
from pydantic import BaseModel, Field
from enum import Enum
from pathlib import Path
from loguru import logger

from app.core.eligibility import (
    CandidateProfile,
    EligibilityResult,
    CategoryProvisions,
    DocumentChecklists
)


class ReportFormat(str, Enum):
    """Supported report formats."""
    PDF = "pdf"
    HTML = "html"
    JSON = "json"
    MARKDOWN = "markdown"
    CALENDAR = "ics"


class ReportConfig(BaseModel):
    """Configuration for report generation."""
    # Format settings
    format: ReportFormat = ReportFormat.PDF
    include_provisions: bool = Field(True, description="Include applicable provisions")
    include_documents: bool = Field(True, description="Include document checklist")
    include_recommendations: bool = Field(True, description="Include recommendations")
    
    # Styling
    logo_path: Optional[str] = Field(None, description="Path to logo image")
    primary_color: str = Field("#1E40AF", description="Primary color (hex)")
    secondary_color: str = Field("#64748B", description="Secondary color (hex)")
    
    # Output
    output_dir: str = Field("./reports", description="Output directory")
    filename_prefix: str = Field("eligibility_report", description="File name prefix")
    
    class Config:
        use_enum_values = True


class ReportGenerator:
    """
    Main report generator - unified interface for all report types.
    
    Generates eligibility reports in multiple formats:
    - PDF: Professional eligibility report
    - HTML: Web-viewable report
    - JSON: Machine-readable data
    - Markdown: Text-based report
    - ICS: Calendar with important dates
    """
    
    def __init__(self, config: Optional[ReportConfig] = None):
        """
        Initialize report generator.
        
        Args:
            config: Report configuration (uses defaults if None)
        """
        self.config = config or ReportConfig()
        
        # Ensure output directory exists
        Path(self.config.output_dir).mkdir(parents=True, exist_ok=True)
        
        logger.info(f"ReportGenerator initialized (format: {self.config.format})")
    
    def generate_eligibility_report(
        self,
        profile: CandidateProfile,
        result: EligibilityResult
    ) -> str:
        """
        Generate eligibility report for a candidate.
        
        Args:
            profile: Candidate profile
            result: Eligibility check result
        
        Returns:
            Path to generated report file
        """
        logger.info(f"Generating {self.config.format} report for {profile.name}")
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = profile.name.replace(" ", "_").lower()
        filename = f"{self.config.filename_prefix}_{safe_name}_{timestamp}"
        
        # Generate based on format
        if self.config.format == ReportFormat.PDF:
            from .pdf_generator import PDFReportGenerator
            generator = PDFReportGenerator(self.config)
            filepath = generator.generate(profile, result, filename)
        
        elif self.config.format == ReportFormat.HTML:
            filepath = self._generate_html(profile, result, filename)
        
        elif self.config.format == ReportFormat.JSON:
            filepath = self._generate_json(profile, result, filename)
        
        elif self.config.format == ReportFormat.MARKDOWN:
            filepath = self._generate_markdown(profile, result, filename)
        
        elif self.config.format == ReportFormat.CALENDAR:
            from .calendar_generator import CalendarGenerator
            generator = CalendarGenerator(self.config)
            filepath = generator.generate(profile, result, filename)
        
        else:
            raise ValueError(f"Unsupported format: {self.config.format}")
        
        logger.info(f"Report generated: {filepath}")
        return filepath
    
    def generate_multiple_jobs_report(
        self,
        profile: CandidateProfile,
        results: List[EligibilityResult]
    ) -> str:
        """
        Generate report for multiple job eligibility results.
        
        Args:
            profile: Candidate profile
            results: List of eligibility results
        
        Returns:
            Path to generated report
        """
        logger.info(f"Generating multi-job report for {profile.name} ({len(results)} jobs)")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = profile.name.replace(" ", "_").lower()
        filename = f"{self.config.filename_prefix}_multiple_{safe_name}_{timestamp}"
        
        if self.config.format == ReportFormat.PDF:
            from .pdf_generator import PDFReportGenerator
            generator = PDFReportGenerator(self.config)
            filepath = generator.generate_multiple(profile, results, filename)
        
        elif self.config.format == ReportFormat.HTML:
            filepath = self._generate_html_multiple(profile, results, filename)
        
        elif self.config.format == ReportFormat.JSON:
            filepath = self._generate_json_multiple(profile, results, filename)
        
        elif self.config.format == ReportFormat.MARKDOWN:
            filepath = self._generate_markdown_multiple(profile, results, filename)
        
        else:
            raise ValueError(f"Multi-job reports not supported for format: {self.config.format}")
        
        logger.info(f"Multi-job report generated: {filepath}")
        return filepath
    
    def _generate_html(self, profile: CandidateProfile, result: EligibilityResult, filename: str) -> str:
        """Generate HTML report."""
        output_path = Path(self.config.output_dir) / f"{filename}.html"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Eligibility Report - {profile.name}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: {self.config.primary_color};
            border-bottom: 3px solid {self.config.primary_color};
            padding-bottom: 10px;
        }}
        h2 {{
            color: {self.config.secondary_color};
            margin-top: 30px;
        }}
        .status {{
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .eligible {{
            background-color: #dcfce7;
            color: #166534;
        }}
        .not-eligible {{
            background-color: #fee2e2;
            color: #991b1b;
        }}
        .info-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin: 20px 0;
        }}
        .info-item {{
            background-color: #f9fafb;
            padding: 10px;
            border-radius: 4px;
        }}
        .info-label {{
            font-weight: bold;
            color: {self.config.secondary_color};
        }}
        .rule {{
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid;
            background-color: #f9fafb;
        }}
        .rule-pass {{
            border-color: #22c55e;
        }}
        .rule-fail {{
            border-color: #ef4444;
        }}
        .recommendation {{
            background-color: #fef3c7;
            border-left: 4px solid #f59e0b;
            padding: 15px;
            margin: 10px 0;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e5e7eb;
            color: #6b7280;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Eligibility Report</h1>
        
        <div class="status {'eligible' if result.eligible else 'not-eligible'}">
            {'✓ ELIGIBLE' if result.eligible else '✗ NOT ELIGIBLE'}
            <div style="font-size: 14px; margin-top: 5px;">
                Confidence: {result.confidence * 100:.0f}%
            </div>
        </div>
        
        <h2>📋 Candidate Information</h2>
        <div class="info-grid">
            <div class="info-item">
                <div class="info-label">Name</div>
                <div>{profile.name}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Age</div>
                <div>{profile.calculate_age()} years</div>
            </div>
            <div class="info-item">
                <div class="info-label">Category</div>
                <div>{profile.category.upper()}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Date of Birth</div>
                <div>{profile.date_of_birth.isoformat()}</div>
            </div>
        </div>
        
        <h2>💼 Job Details</h2>
        <div class="info-item">
            <div class="info-label">Position</div>
            <div>{result.job_title}</div>
        </div>
        
        <h2>📊 Eligibility Criteria</h2>
        {''.join([
            f'''<div class="rule rule-{'pass' if rule.get('eligible') else 'fail'}">
                <strong>{rule.get('rule_type', 'unknown').upper()}</strong>: 
                {'✓ Meets requirements' if rule.get('eligible') else f"✗ {rule.get('reason', 'Not met')}"}
            </div>'''
            for rule in result.rules_checked
        ])}
        
        {f'''
        <h2>💡 Recommendations</h2>
        {''.join([f'<div class="recommendation">{rec}</div>' for rec in result.recommendations])}
        ''' if result.recommendations else ''}
        
        <div class="footer">
            Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | BharatGov AI
        </div>
    </div>
</body>
</html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(output_path)
    
    def _generate_json(self, profile: CandidateProfile, result: EligibilityResult, filename: str) -> str:
        """Generate JSON report."""
        import json
        from datetime import date, datetime
        
        output_path = Path(self.config.output_dir) / f"{filename}.json"
        
        # Custom JSON encoder for dates
        class DateTimeEncoder(json.JSONEncoder):
            def default(self, obj):
                if isinstance(obj, (date, datetime)):
                    return obj.isoformat()
                return super().default(obj)
        
        report_data = {
            "generated_at": datetime.now().isoformat(),
            "candidate": profile.dict(),
            "eligibility": result.dict(),
            "metadata": {
                "generator": "BharatGov AI",
                "version": "1.0"
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, cls=DateTimeEncoder)
        
        return str(output_path)
    
    def _generate_markdown(self, profile: CandidateProfile, result: EligibilityResult, filename: str) -> str:
        """Generate Markdown report."""
        output_path = Path(self.config.output_dir) / f"{filename}.md"
        
        status_emoji = "✓" if result.eligible else "✗"
        status_text = "ELIGIBLE" if result.eligible else "NOT ELIGIBLE"
        
        md_content = f"""# 🎯 Eligibility Report

## {status_emoji} {status_text}

**Confidence:** {result.confidence * 100:.0f}%

---

## 📋 Candidate Information

- **Name:** {profile.name}
- **Age:** {profile.calculate_age()} years
- **Date of Birth:** {profile.date_of_birth.isoformat()}
- **Category:** {profile.category.upper()}
- **Gender:** {profile.gender if isinstance(profile.gender, str) else profile.gender.value.capitalize()}
- **Domicile:** {profile.domicile_state or 'Not specified'}

## 💼 Job Details

**Position:** {result.job_title}
{f"**Job Code:** {result.job_code}" if result.job_code else ""}

---

## 📊 Eligibility Criteria

"""
        
        for rule in result.rules_checked:
            rule_emoji = "✓" if rule.get('eligible') else "✗"
            rule_type = rule.get('rule_type', 'unknown').upper()
            md_content += f"### {rule_emoji} {rule_type}\n\n"
            
            if rule.get('eligible'):
                md_content += "✓ Meets requirements\n\n"
            else:
                md_content += f"✗ {rule.get('reason', 'Not met')}\n\n"
        
        if result.recommendations:
            md_content += "---\n\n## 💡 Recommendations\n\n"
            for rec in result.recommendations:
                md_content += f"- {rec}\n"
        
        if result.missing_requirements:
            md_content += "\n## ⚠️ Missing Requirements\n\n"
            for req in result.missing_requirements:
                md_content += f"- {req}\n"
        
        md_content += f"\n---\n\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by BharatGov AI*\n"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return str(output_path)
    
    def _generate_html_multiple(self, profile: CandidateProfile, results: List[EligibilityResult], filename: str) -> str:
        """Generate HTML report for multiple jobs."""
        output_path = Path(self.config.output_dir) / f"{filename}.html"
        
        eligible_count = sum(1 for r in results if r.eligible)
        
        jobs_html = ""
        for i, result in enumerate(results, 1):
            status_class = "eligible" if result.eligible else "not-eligible"
            status_text = "✓ ELIGIBLE" if result.eligible else "✗ NOT ELIGIBLE"
            
            jobs_html += f"""
            <div class="job-card {status_class}">
                <h3>{i}. {result.job_title}</h3>
                <div class="status-badge">{status_text}</div>
                <div>Confidence: {result.confidence * 100:.0f}%</div>
            </div>
            """
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Multiple Jobs Report - {profile.name}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 1000px; margin: 0 auto; padding: 20px; }}
        .container {{ background-color: white; padding: 30px; border-radius: 8px; }}
        h1 {{ color: {self.config.primary_color}; }}
        .summary {{ background-color: #f9fafb; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .job-card {{ padding: 15px; margin: 15px 0; border-radius: 8px; border-left: 4px solid; }}
        .job-card.eligible {{ background-color: #dcfce7; border-color: #22c55e; }}
        .job-card.not-eligible {{ background-color: #fee2e2; border-color: #ef4444; }}
        .status-badge {{ display: inline-block; padding: 5px 10px; border-radius: 4px; margin: 10px 0; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Multiple Jobs Eligibility Report</h1>
        
        <div class="summary">
            <h2>Summary</h2>
            <p><strong>Candidate:</strong> {profile.name}</p>
            <p><strong>Total Jobs Checked:</strong> {len(results)}</p>
            <p><strong>Eligible Jobs:</strong> {eligible_count}</p>
            <p><strong>Not Eligible:</strong> {len(results) - eligible_count}</p>
        </div>
        
        <h2>Job-wise Results</h2>
        {jobs_html}
        
        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; color: #6b7280; font-size: 12px;">
            Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | BharatGov AI
        </div>
    </div>
</body>
</html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(output_path)
    
    def _generate_json_multiple(self, profile: CandidateProfile, results: List[EligibilityResult], filename: str) -> str:
        """Generate JSON report for multiple jobs."""
        import json
        
        output_path = Path(self.config.output_dir) / f"{filename}.json"
        
        report_data = {
            "generated_at": datetime.now().isoformat(),
            "candidate": profile.dict(),
            "total_jobs": len(results),
            "eligible_count": sum(1 for r in results if r.eligible),
            "results": [r.dict() for r in results],
            "metadata": {
                "generator": "BharatGov AI",
                "version": "1.0"
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return str(output_path)
    
    def _generate_markdown_multiple(self, profile: CandidateProfile, results: List[EligibilityResult], filename: str) -> str:
        """Generate Markdown report for multiple jobs."""
        output_path = Path(self.config.output_dir) / f"{filename}.md"
        
        eligible_count = sum(1 for r in results if r.eligible)
        
        md_content = f"""# 📊 Multiple Jobs Eligibility Report

## Candidate: {profile.name}

**Summary:**
- Total Jobs Checked: {len(results)}
- Eligible Jobs: {eligible_count}
- Not Eligible: {len(results) - eligible_count}

---

## Job-wise Results

"""
        
        for i, result in enumerate(results, 1):
            status_emoji = "✓" if result.eligible else "✗"
            status_text = "ELIGIBLE" if result.eligible else "NOT ELIGIBLE"
            
            md_content += f"""### {i}. {result.job_title}

**Status:** {status_emoji} {status_text}  
**Confidence:** {result.confidence * 100:.0f}%

"""
        
        md_content += f"\n---\n\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by BharatGov AI*\n"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return str(output_path)


logger.info("ReportGenerator module loaded")
