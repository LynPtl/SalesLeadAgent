import os
import google.generativeai as genai
from tools import fetch_web_content
from typing import List, Dict, Optional
import tenacity
import google.api_core.exceptions as api_exceptions
from bs4 import BeautifulSoup
import json

class KeyPersonnelAgent:
    def __init__(self):
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Security Error: GOOGLE_API_KEY environment variable is not set. Please set it to run the agent.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash-lite')
        print("KeyPersonnelAgent initialized.")

    @tenacity.retry(
        wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
        stop=tenacity.stop_after_attempt(5),
        retry=tenacity.retry_if_exception_type((genai.types.BlockedPromptException, api_exceptions.GoogleAPIError)),
        before_sleep=tenacity.before_sleep_log(print, 20)
    )
    def identify_key_personnel(self, company_url: str) -> List[Dict[str, str]]:
        """
        Identifies key personnel from a company's website.
        """
        print(f"KeyPersonnelAgent identifying personnel from: {company_url}")

        # Step 1: Fetch the main page to find links to relevant pages
        main_page_content = fetch_web_content(company_url)
        if not main_page_content:
            print(f"Could not fetch main page content from {company_url}")
            return []

        # Step 2: Discover relevant links using BeautifulSoup
        soup = BeautifulSoup(main_page_content, 'html.parser')
        relevant_links = set()
        keywords = ["about", "team", "leadership", "company", "management"]
        
        for link in soup.find_all('a', href=True):
            link_text = link.get_text(strip=True).lower()
            href = link['href']
            
            if any(keyword in link_text for keyword in keywords) or any(keyword in href for keyword in keywords):
                # Construct absolute URL if the link is relative
                from urllib.parse import urljoin
                absolute_url = urljoin(company_url, href)
                relevant_links.add(absolute_url)

        if not relevant_links:
            print(f"No relevant links found on the main page for {company_url}. Analyzing main page content as a fallback.")
            all_relevant_content = main_page_content
        else:
            print(f"Discovered relevant links: {relevant_links}")
            all_relevant_content = ""
            for page_url in relevant_links:
                content = fetch_web_content(page_url)
                if content:
                    all_relevant_content += f"\n--- Content from {page_url} ---\n"
                    all_relevant_content += content[:4000] # Limit content per page
        
        personnel_list = []
        if all_relevant_content:
            # Step 3: Use Gemini to extract personnel information
            prompt = f"""
            From the following text, identify key personnel (e.g., CEO, CTO, Head of Sales, Marketing Director) and their respective titles.
            Extract this information in a structured JSON format, like this:
            [
                {{"name": "Person Name", "title": "Person Title"}},
                {{"name": "Another Person", "title": "Another Title"}}
            ]
            If no personnel are found, return an empty list [].

            Text to analyze:
            {all_relevant_content[:8000]}
            """

            try:
                response = self.model.generate_content(prompt)
                # Attempt to parse the response as JSON
                json_str = response.text.strip()
                if json_str.startswith("```json"):
                    json_str = json_str[len("```json"):
].strip()
                if json_str.endswith("```"):
                    json_str = json_str[:-len("```")].strip()
                
                personnel_list = json.loads(json_str) # Use json.loads() for safe and robust parsing
                if not isinstance(personnel_list, list):
                    personnel_list = [] # Ensure it's a list
            except Exception as e:
                print(f"Error identifying personnel with Gemini or parsing response: {e}")
                personnel_list = []
        else:
            print(f"No relevant content found for key personnel identification from {company_url}")

        return personnel_list

if __name__ == "__main__":
    # Example usage
    personnel_agent = KeyPersonnelAgent()
    company_url_example = "https://www.bytedance.com/en/"
    key_personnel = personnel_agent.identify_key_personnel(company_url_example)
    
    print("\n--- Key Personnel ---")
    if key_personnel:
        for person in key_personnel:
            print(f"Name: {person.get('name')}, Title: {person.get('title')}")
    else:
        print("No key personnel identified.")