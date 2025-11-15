import os
import google.generativeai as genai
from typing import Dict, List, Optional
import tenacity
import google.api_core.exceptions as api_exceptions

class BriefingGeneratorAgent:
    def __init__(self):
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Security Error: GOOGLE_API_KEY environment variable is not set. Please set it to run the agent.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash-lite')
        print("BriefingGeneratorAgent initialized.")

    @tenacity.retry(
        wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
        stop=tenacity.stop_after_attempt(5),
        retry=tenacity.retry_if_exception_type((genai.types.BlockedPromptException, api_exceptions.GoogleAPIError)),
        before_sleep=tenacity.before_sleep_log(print, 20)
    )
    def generate_briefing(self, company_profile: Dict, key_personnel: List[Dict], potential_needs: List[str]) -> str:
        """
        Generates a comprehensive sales intelligence briefing.
        """
        print(f"BriefingGeneratorAgent generating briefing for {company_profile.get('company_name')}")

        company_name = company_profile.get("company_name", "N/A")
        official_website = company_profile.get("official_website", "N/A")
        company_summary = company_profile.get("summary", "No summary available.")
        recent_news = company_profile.get("recent_news_info", "No recent news available.")

        personnel_str = "No key personnel identified."
        if key_personnel:
            personnel_str = "\n".join([f"- {p.get('name', 'N/A')}: {p.get('title', 'N/A')}" for p in key_personnel])

        needs_str = "No specific needs identified."
        if potential_needs:
            needs_str = "\n".join([f"- {need}" for need in potential_needs])

        prompt = f"""
        Generate a concise and actionable Sales Intelligence Briefing for the sales team based on the following information.
        The briefing should be structured with clear headings and bullet points, focusing on key takeaways for a salesperson.

        --- Sales Intelligence Briefing ---

        **Target Company:** {company_name}
        **Official Website:** {official_website}

        **1. Company Overview:**
        {company_summary}

        **2. Recent Activities & News:**
        {recent_news}

        **3. Key Personnel:**
        {personnel_str}

        **4. Potential Business Needs & Opportunities:**
        {needs_str}

        **5. Suggested Sales Approach/Talking Points:**
        Based on the identified needs and company profile, suggest 2-3 high-level talking points or angles a salesperson could use when approaching this company.

        --- End of Briefing ---
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating briefing with Gemini: {e}")
            return f"Error generating briefing: {e}"

if __name__ == "__main__":
    # Example usage
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY environment variable not set.")
    else:
        briefing_agent = BriefingGeneratorAgent()
        
        # Example data (would come from previous agents)
        example_company_profile = {
            "company_name": "Tech Innovations Inc.",
            "official_website": "https://www.techinnovations.com",
            "summary": "Tech Innovations Inc. is a leading provider of cloud-based AI solutions for enterprise clients. They recently secured a Series C funding round and are looking to expand their market reach.",
            "recent_news_info": "Tech Innovations Inc. announced a new partnership with a major e-commerce platform to integrate their AI-powered recommendation engine. They are also actively hiring for senior sales and marketing roles."
        }
        
        example_key_personnel = [
            {"name": "Jane Doe", "title": "CEO"},
            {"name": "John Smith", "title": "Head of Sales"},
            {"name": "Alice Brown", "title": "Marketing Director"}
        ]

        example_potential_needs = [
            "- Need for advanced talent acquisition solutions to support rapid hiring.",
            "- Opportunity to offer marketing automation tools to enhance new product launches.",
            "- Potential for cloud infrastructure optimization services due to increased scale."
        ]

        briefing = briefing_agent.generate_briefing(
            example_company_profile,
            example_key_personnel,
            example_potential_needs
        )
        
        print("\n" + briefing)
