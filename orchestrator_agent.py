import os
import google.generativeai as genai
import time
import tenacity
import google.api_core.exceptions as api_exceptions
from company_profiler_agent import CompanyProfilerAgent
from key_personnel_agent import KeyPersonnelAgent
from needs_analysis_agent import NeedsAnalysisAgent
from briefing_generator_agent import BriefingGeneratorAgent

class OrchestratorAgent:
    def __init__(self):
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Security Error: GOOGLE_API_KEY environment variable is not set. Please set it to run the agent.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash-lite')
        print("OrchestratorAgent initialized.")

        # Initialize sub-agents
        self.company_profiler = CompanyProfilerAgent()
        self.key_personnel_agent = KeyPersonnelAgent()
        self.needs_analysis_agent = NeedsAnalysisAgent()
        self.briefing_generator = BriefingGeneratorAgent()

    def process_company_request(self, company_identifier: str, company_url: str | None = None) -> str:
        """
        Processes a request for company intelligence by orchestrating sub-agents.
        """
        print(f"\n--- OrchestratorAgent: Starting intelligence gathering for {company_identifier} ---")

        # Step 1: Get Company Profile (which now includes finding the URL if not provided)
        print("\nOrchestratorAgent: Calling CompanyProfilerAgent...")
        company_profile = self.company_profiler.get_company_profile(company_identifier, company_url)
        session_data = {"company_profile": company_profile}
        print("--- Company Profiler Output ---")
        import json
        print(json.dumps(company_profile, indent=2, ensure_ascii=False))
        print("---------------------------------")

        # If URL discovery failed, we can't proceed with other agents
        if not company_profile.get("official_website"):
            print("\nOrchestratorAgent: Halting process as no official website could be determined.")
            return "Process halted: Could not determine the official website."

        # Step 2: Identify Key Personnel
        print("\nOrchestratorAgent: Calling KeyPersonnelAgent...")
        key_personnel = self.key_personnel_agent.identify_key_personnel(company_profile["official_website"])
        session_data["key_personnel"] = key_personnel
        print("--- Key Personnel Output ---")
        print(json.dumps(key_personnel, indent=2, ensure_ascii=False))
        print("----------------------------")

        # Step 3: Analyze Needs
        print("\nOrchestratorAgent: Calling NeedsAnalysisAgent...")
        potential_needs = self.needs_analysis_agent.analyze_needs(
            company_profile,
            session_data.get("key_personnel", [])
        )
        session_data["potential_needs"] = potential_needs
        print("--- Needs Analysis Output ---")
        print(json.dumps(potential_needs, indent=2, ensure_ascii=False))
        print("-----------------------------")

        # Step 4: Generate Briefing
        print("\nOrchestratorAgent: Calling BriefingGeneratorAgent...")
        final_briefing = self.briefing_generator.generate_briefing(
            company_profile,
            session_data.get("key_personnel", []),
            potential_needs
        )
        session_data["final_briefing"] = final_briefing
        print(f"\n--- OrchestratorAgent: Finished intelligence gathering for {company_identifier} ---")

        return final_briefing

if __name__ == "__main__":
    import argparse

    # Setup to allow running with default or provided args
    parser = argparse.ArgumentParser(description="Sales Lead Intelligence Agent")
    parser.add_argument("company_name", type=str, nargs='?', default="NVIDIA", help="The name of the target company.")
    parser.add_argument("company_url", type=str, nargs='?', default="https://www.nvidia.com", help="(Optional) The pre-discovered official URL of the target company.")
    args = parser.parse_args()

    orchestrator = OrchestratorAgent()
    
    company_name = args.company_name
    company_url = args.company_url
    
    print("\n\n=====================================================")
    print(f"Processing request for {company_name}...")
    print("=====================================================")
    briefing = orchestrator.process_company_request(company_name, company_url)
    print(f"\n--- FINAL BRIEFING FOR {company_name.upper()} ---")
    print(briefing)