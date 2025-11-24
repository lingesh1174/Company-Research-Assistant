import time
import json
from research_scanner import ResearchScanner
from conflict_detector import ConflictDetector
from gemini_writer import GeminiWriter
import textwrap
import typing

class MainAgent:
    def __init__(self):
        self.scanner = ResearchScanner()
        self.detector = ConflictDetector()
        self.writer = GeminiWriter()
        self.logs = []

    def _log_update(self, msg, on_update):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_msg = f"[{timestamp}] {msg}"
        self.logs.append(log_msg)
        if on_update:
            on_update(log_msg)

    def summarize_research_to_text(self, research_obj: dict) -> str:
        """
        Converts the structured research object into a clean Markdown report.
        **No hardcoded defaults are injected here.**
        """
        profile_content = research_obj.get("profile", {})
        trends_content = research_obj.get("trends_opportunities", {})

        # Ensure content is loaded, even if it's the failure message
        try:
            profile_str = json.dumps(profile_content, indent=2)
        except (json.JSONDecodeError, TypeError):
             profile_str = str(profile_content)
        
        try:
             trends_str = json.dumps(trends_content, indent=2)
        except (json.JSONDecodeError, TypeError):
             trends_str = str(trends_content)
        

        prompt = f"""
        You are an expert business analyst. Take the following structured research 
        content (JSON) and convert it into a well-structured, professional business report in **Markdown format**.

        Focus on the following sections, using appropriate Markdown headers and bullet points:
        1. **Company Profile & Leadership**
        2. **Key Market Trends**
        3. **Strategic Opportunities**

        --- RAW PROFILE JSON ---
        {profile_str}
        --- RAW TRENDS/OPPORTUNITIES JSON ---
        {trends_str}

        BEGIN REPORT:
        """
        
        response = self.writer.model.generate_content(prompt, temperature=0.1) 
        return response.text

    def run(self, company, on_update=None):
        self.logs = []
        u = lambda msg: self._log_update(msg, on_update)

        u("Initializing research run...")
        research_obj = self.scanner.scan_company(company, provide_updates_callback=u)
        
        u("Synthesizing research data into readable report...")
        research_text_summary = self.summarize_research_to_text(research_obj)
        
        u("Running conflict detection...")
        conflicts = self.detector.detect_conflicts(research_obj)
        u("Summarizing conflict detection for user interactivity...")
        conflicts_msg = self.detector.summarize_for_user(conflicts)
        
        u("Drafting account plan...")
        plan = self.writer.write_account_plan(company, conflicts, research_text_summary) 
        
        u("Drafting final executive summary...")
        summary = self.writer.write_final_summary(company, research_text_summary, plan, conflicts)

        u("Run complete.")
        
        return {
            "research": research_obj,
            "research_summary_text": research_text_summary,
            "conflicts": conflicts,
            "conflicts_msg": conflicts_msg,
            "plan": plan,
            "summary": summary,
            "updates": self.logs
        }
    
    def refine_plan_with_overrides(self, company, conflicts, research_summary, overrides):
        plan = self.writer.write_account_plan(company, conflicts, research_summary, plan_overrides=overrides)
        summary = self.writer.write_final_summary(company, research_summary, plan, conflicts)
        return {"plan": plan, "summary": summary}