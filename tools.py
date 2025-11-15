import requests
from bs4 import BeautifulSoup
from typing import Optional

import requests
from bs4 import BeautifulSoup
from typing import Optional
import tenacity

@tenacity.retry(
    wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
    stop=tenacity.stop_after_attempt(3),
    retry=tenacity.retry_if_exception_type(requests.exceptions.RequestException)
)
def fetch_web_content(url: str) -> Optional[str]:
    """
    Fetches the content of a given URL and extracts readable text.
    Retries on network-related errors.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=20) # Increased timeout
        response.raise_for_status()  # Raise an exception for HTTP errors

        # Use 'html.parser' and specify encoding to handle different charsets
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script_or_style in soup(['script', 'style']):
            script_or_style.decompose()

        # Get text
        text = soup.get_text()

        # Break into lines and remove leading/trailing space on each
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)

        return text

    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        raise # Re-raise the exception to trigger tenacity retry
    except Exception as e:
        print(f"An unexpected error occurred while processing {url}: {e}")
        return None

if __name__ == "__main__":
    # Example usage
    test_url = "https://www.google.com" # Replace with a real URL for testing
    content = fetch_web_content(test_url)
    if content:
        print(f"Content from {test_url}:\n{content[:500]}...") # Print first 500 characters
    else:
        print(f"Failed to fetch content from {test_url}")
