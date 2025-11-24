from config import get_model
import textwrap

class GeminiWriter:
    def __init__(self):
        self.model = get_model()

    def _base_prompt(self, company, conflicts, research_summary, plan_overrides=None):
        prompt = textwrap.dedent(f"""
            You are an expert business strategist. Create a strategic account plan for: {company}

            Inputs:
            - Conflicts / risks: {conflicts}
            - Research summary (synthesized): {research_summary}

            Output must include these sections and clearly labeled headers:
            1) Executive Summary
            2) Strategic Recommendations
            3) Revenue Opportunities (quantified where possible)
            4) Partnership Roadmap (milestones + partners)
            5) Talent Acquisition Strategy
            6) Implementation timeline (quarterly)
            7) Metrics / KPIs to track success

            If 'plan_overrides' is provided (user edits), integrate them and keep style concise and executive.
        """)
        if plan_overrides:
            prompt += "\n\nPlan overrides (user edits):\n" + plan_overrides
        return prompt

    def write_account_plan(self, company, conflicts, research_summary, plan_overrides=None):
        prompt = self._base_prompt(company, conflicts, research_summary, plan_overrides)
        response = self.model.generate_content(prompt, temperature=0.3, max_output_tokens=1200)
        return response.text

    def write_final_summary(self, company, research, plan, conflicts):
        prompt = textwrap.dedent(f"""
            Create a clean final executive summary for {company} that:
            - Distills the Research into 3 bullets
            - Lists Top 3 strategic actions from the plan
            - Calls out the top conflict/risk and an immediate mitigation step

            Research:
            {research}

            Plan:
            {plan}

            Conflicts:
            {conflicts}
        """)
        response = self.model.generate_content(prompt)
        return response.text