import os
import google.generativeai as genai
import tenacity
import google.api_core.exceptions as api_exceptions
from tools import fetch_web_content
from googlesearch import search

class CompanyProfilerAgent:
    def __init__(self):
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Security Error: GOOGLE_API_KEY environment variable is not set. Please set it to run the agent.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash-lite')
        print("CompanyProfilerAgent initialized.")

    def find_official_url(self, company_name: str) -> tuple[str | None, str | None]:
        """
        Uses the googlesearch library to find the official URL for a company.
        """
        print(f"--- Performing real Google Search for: {company_name} ---")
        try:
            query = f"{company_name} official website"
            if company_name == "字节跳动":
                query = "bytedance official website"
            
            # Get the first result from the search
            search_results = list(search(query, num_results=1, lang="en"))
            if not search_results:
                print("Google Search returned no results.")
                return None, None
            
            url = search_results[0]
            recent_news = f"Simulated news: {company_name} is making headlines." # News simulation remains
            return url, recent_news
        except Exception as e:
            print(f"An error occurred during Google Search: {e}")
            return None, None

    @tenacity.retry(
        wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
        stop=tenacity.stop_after_attempt(5),
        retry=tenacity.retry_if_exception_type((genai.types.BlockedPromptException, api_exceptions.GoogleAPIError)),
        before_sleep=tenacity.before_sleep_log(print, 20)
    )
    def get_company_profile(self, company_identifier: str, company_url: str | None = None) -> dict:
        """
        Gathers a profile for the given company.
        If a URL is provided, it uses it directly.
        Otherwise, it attempts to find one via Google Search.
        """
        print(f"CompanyProfilerAgent profiling company: {company_identifier}")
        recent_news_info = "N/A"

        # Step 1: Determine the URL
        if not company_url:
            print("No URL provided, attempting to find one via Google Search...")
            company_url, recent_news_info = self.find_official_url(company_identifier)
        else:
            print(f"Using provided URL: {company_url}")
            recent_news_info = f"Simulated news: {company_identifier} is making headlines." # Simulate news when URL is provided

        if not company_url:
            print(f"Could not determine official website for {company_identifier}. Aborting profile generation.")
            return {
                "company_name": company_identifier,
                "official_website": None,
                "summary": "Could not find official website.",
                "recent_news_info": "N/A"
            }
            
        print(f"Using URL for analysis: {company_url}")

        # Step 2: Fetch content from the company's website
        website_content = fetch_web_content(company_url)
        
        company_summary = "No detailed summary available."
        if website_content:
            # Step 3: Use Gemini to summarize the website content
            prompt = f"""
            Summarize the following text to create a concise company profile, focusing on their main business, products/services, mission, and key differentiators.
            Ignore boilerplate text like footers, navigation, privacy policies, and terms of service.
            Keep the summary under 200 words.

            Text to summarize:
            {website_content[:4000]}
            """
            try:
                response = self.model.generate_content(prompt)
                company_summary = response.text
            except Exception as e:
                print(f"Error summarizing content with Gemini: {e}")
                company_summary = f"Could not summarize content due to an error: {e}"
        else:
            company_summary = f"Could not fetch website content from {company_url} to create a profile."

        # Combine information
        profile = {
            "company_name": company_identifier,
            "official_website": company_url,
            "summary": company_summary,
            "recent_news_info": recent_news_info
        }
        return profile

if __name__ == "__main__":
    # Example usage
    profiler = CompanyProfilerAgent()
    company_data = profiler.get_company_profile("ByteDance")
    print("\n--- Company Profile ---")
    import json
    print(json.dumps(company_data, indent=2, ensure_ascii=False))
