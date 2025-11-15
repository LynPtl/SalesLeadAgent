import os
import google.generativeai as genai
from typing import Dict, List, Optional
import tenacity
import google.api_core.exceptions as api_exceptions

class NeedsAnalysisAgent:
    def __init__(self):
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Security Error: GOOGLE_API_KEY environment variable is not set. Please set it to run the agent.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash-lite')
        print("NeedsAnalysisAgent initialized.")

    @tenacity.retry(
        wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
        stop=tenacity.stop_after_attempt(5),
        retry=tenacity.retry_if_exception_type((genai.types.BlockedPromptException, api_exceptions.GoogleAPIError)),
        before_sleep=tenacity.before_sleep_log(print, 20)
    )
    def analyze_needs(self, company_profile: Dict, key_personnel: List[Dict]) -> List[str]:
        """
        Analyzes the company profile and key personnel to infer potential business needs.
        """
        print(f"NeedsAnalysisAgent analyzing needs for {company_profile.get('company_name')}")

        company_summary = company_profile.get("summary", "No summary available.")
        recent_news = company_profile.get("recent_news_info", "No recent news available.")
        
        personnel_info = ""
        if key_personnel:
            personnel_info = "Key Personnel:\n"
            for person in key_personnel:
                personnel_info += f"- {person.get('name')}: {person.get('title')}\n"
        
        prompt = f"""
        Based on the following company information, identify potential business needs, pain points, or opportunities that a sales team could address.
        Think about what products or services a company with this profile might need.
        
        Return your answer as a JSON formatted list of strings. Each string should be a concise business need.
        Example: ["Need for scalable cloud infrastructure to support growth", "Opportunity to enhance user engagement with new tools", "Requirement for advanced data analytics solutions"]

        Company Name: {company_profile.get('company_name')}
        Company Summary: {company_summary}
        Recent News/Info: {recent_news}
        {personnel_info}

        JSON Output:
        """

        try:
            response = self.model.generate_content(prompt)
            # Clean the response to get a valid JSON string
            json_str = response.text.strip().replace("```json", "").replace("```", "").strip()
            
            import json
            needs_list = json.loads(json_str)
            if isinstance(needs_list, list):
                return needs_list
            else:
                return []
        except Exception as e:
            print(f"Error analyzing needs with Gemini or parsing JSON response: {e}")
            return [f"Could not analyze needs due to an error: {e}"]

if __name__ == "__main__":
    # Example usage
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY environment variable not set.")
    else:
        needs_agent = NeedsAnalysisAgent()
        
        # Example company profile (would come from CompanyProfilerAgent)
        example_company_profile = {
            "company_name": "Tech Innovations Inc.",
            "official_website": "https://www.techinnovations.com",
            "summary": "Tech Innovations Inc. is a leading provider of cloud-based AI solutions for enterprise clients. They recently secured a Series C funding round and are looking to expand their market reach.",
            "recent_news_info": "Tech Innovations Inc. announced a new partnership with a major e-commerce platform to integrate their AI-powered recommendation engine. They are also actively hiring for senior sales and marketing roles."
        }
        
        # Example key personnel (would come from KeyPersonnelAgent)
        example_key_personnel = [
            {"name": "Jane Doe", "title": "CEO"},
            {"name": "John Smith", "title": "Head of Sales"},
            {"name": "Alice Brown", "title": "Marketing Director"}
        ]

        potential_needs = needs_agent.analyze_needs(example_company_profile, example_key_personnel)
        
        print("\n--- Potential Business Needs ---")
        for need in potential_needs:
            print(need)

        # Another example with less info
        print("\n--- Potential Business Needs (Minimal Info) ---")
        minimal_profile = {
            "company_name": "Local Bakery",
            "summary": "A small local bakery known for its artisanal bread.",
            "recent_news_info": "Recently opened a second location."
        }
        minimal_personnel = []
        minimal_needs = needs_agent.analyze_needs(minimal_profile, minimal_personnel)
        for need in minimal_needs:
            print(need)
