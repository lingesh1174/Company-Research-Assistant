from config import get_model
import textwrap

class ConflictDetector:
    def __init__(self):
        self.model = get_model()

    def detect_conflicts(self, research_text):
        prompt = textwrap.dedent(f"""
            Analyze the following synthesized research and return:
            1) A short bullet list of conflicts (internal/external).
            2) For each conflict, indicate confidence (low/medium/high).
            3) For conflicts that are medium or low confidence, propose one follow-up source or query to verify.

            RESEARCH:
            {research_text}

            Output as JSON-like bullets. Use short lines.
        """)
        response = self.model.generate_content(prompt)
        return response.text

    def summarize_for_user(self, conflicts_text):
        """
        Create a human-friendly message the agent can speak to the user:
        e.g. "I'm finding conflicting info about X (confidence: low). Want me to dig deeper?"
        """
        prompt = textwrap.dedent(f"""
            Take the following conflict detection output and convert it into 2-4 conversational update sentences that:
            - Explain the most important conflict
            - Give the confidence level
            - Ask the user whether to dig deeper or ignore
            Conflicts text:
            {conflicts_text}
        """)
        response = self.model.generate_content(prompt)
        return response.text