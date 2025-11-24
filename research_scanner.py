import os
from config import get_model
from source_fetcher import SourceFetcher
import textwrap
import json
import typing

class ResearchScanner:
    def __init__(self):
        self.model = get_model()
        self.fetcher = SourceFetcher()

    def _extract_facts_prompt(self, company, sources: typing.List[dict]):
        # Phase 1: Simple Extraction (Model's ONLY job is to pull facts)
        prompt_parts = [f"Company: {company}", "", "RAW SOURCES:"]
        for s in sources:
            prompt_parts.append(f"--- Source: {s.get('source')} ---")
            prompt_parts.append(f"TITLE: {s.get('title', s.get('url', ''))}")
            prompt_parts.append(f"CONTENT SNIPPET: {s.get('content', 'Error/No content.')[:1500]}") 
            prompt_parts.append("")
        
        prompt_parts.append(textwrap.dedent("""
            Task: You are a data extraction bot. Based ONLY on the sources above, extract ALL facts related to the company into a simple, single-level JSON object.
            
            - Find the company's full name, industry, **founder**, **current CEO**, key products, major business segments, and major market trends.
            
            Format output strictly as JSON. Use simple string values for each fact. If a fact is NOT found, set its value to "NOT FOUND".
            
            Example keys: ['company_name', 'industry', 'founder', 'ceo', 'products', 'segments', 'trends']
        """))
        return "\n".join(prompt_parts)

    def _synthesize_final_prompt(self, company, extracted_facts: str):
        # Phase 2: Complex Synthesis and Formatting (Higher Resilience)
        return textwrap.dedent(f"""
            Company: {company}
            
            --- CLEANED AND EXTRACTED FACTS (JSON) ---
            {extracted_facts}
            
            Task: Convert the EXTRACTED FACTS above into the final, structured JSON format required for the account plan generator.
            
            1. Create the 'profile' object: Include Industry overview, Founder/CEO, Key products/services, Major business segments, and Competitor snapshot.
            2. Create the 'trends_opportunities' object: Identify Key market trends and Potential business opportunities.
            3. Highlight conflicts based on any inconsistencies found in the extracted facts.
            
            CRITICAL OUTPUT INSTRUCTIONS:
            - Your ENTIRE output must be a single, valid JSON object.
            - If a field is missing or marked 'NOT FOUND' in the extracted facts, state this explicitly in the final JSON field value.
            
            - Format output strictly as JSON with top-level keys:
              - profile
              - trends_opportunities
              - conflicts
              - raw_sources_summary (Write a short, 1-2 sentence summary of the source content used.)
        """)

    def scan_company(self, company, provide_updates_callback=None):
        if provide_updates_callback:
            provide_updates_callback("Starting multi-source fetch (wikipedia, website, news)...")

        sources = self.fetcher.fetch_all(company)

        if provide_updates_callback:
            provide_updates_callback(f"Fetched {len(sources)} source groups. PHASE 1: Extracting key facts...")

        # --- PHASE 1: SIMPLE EXTRACTION ---
        extract_prompt = self._extract_facts_prompt(company, sources)
        response_ext = self.model.generate_content(
            extract_prompt, 
            temperature=0.1
        )
        extracted_facts = response_ext.text
        
        if provide_updates_callback:
            provide_updates_callback("PHASE 2: Synthesizing facts into final structure...")

        # --- PHASE 2: COMPLEX SYNTHESIS ---
        synthesis_prompt = self._synthesize_final_prompt(company, extracted_facts)
        response_syn = self.model.generate_content(
            synthesis_prompt,
            temperature=0.2 
        )
        text = response_syn.text

        # 🔑 CRITICAL FIX: Strip markdown tags before parsing
        if text.startswith("```json"):
            text = text.strip()
            text = text.lstrip("```json").rstrip("```")
        # ----------------------------------------------------

        # Try to parse JSON
        try:
            parsed = json.loads(text)
            result = {
                "profile": parsed.get("profile", ""),
                "trends_opportunities": parsed.get("trends_opportunities", ""),
                "conflicts": parsed.get("conflicts", ""),
                "raw_sources_summary": parsed.get("raw_sources_summary", ""),
                "raw_sources": sources
            }
        except json.JSONDecodeError as e:
            if provide_updates_callback:
                 provide_updates_callback(f"❌ JSON PARSE ERROR (Synthesis): {e}. Model returned: {text[:200]}")
            result = {
                "profile": "",
                "trends_opportunities": "",
                "conflicts": f"CRITICAL ERROR: Failed to parse structured JSON. Raw text received: {text[:500]}",
                "raw_sources_summary": text, 
                "raw_sources": sources
            }

        if provide_updates_callback:
            provide_updates_callback("Synthesis complete.")
        return result