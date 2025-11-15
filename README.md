# Sales Lead Intelligence Agent

A multi-agent system designed to automate sales research and generate actionable intelligence briefings for any target company.

This project was developed as a Capstone for the **5-Day AI Agents Intensive Course with Google**. It demonstrates a robust, end-to-end application of modern agentic design patterns.

## Features

- **Dynamic Company Processing:** Simply provide a company name, and the system handles the rest.
- **Automated URL Discovery:** Utilizes a real-time Google search to find the company's official website, eliminating guesswork.
- **Intelligent Web Scraping:** Fetches and parses website content to extract meaningful information.
- **Multi-Agent Analysis:** Orchestrates a team of specialized AI agents to perform deep analysis:
    - Company Profiling
    - Key Personnel Identification
    - Business Needs Analysis
- **Actionable Briefing Generation:** Synthesizes all gathered intelligence into a concise, structured sales briefing.
- **Flexible URL Override:** Optionally provide a direct URL to bypass the search step for maximum reliability.

## Architecture

The system is built on a sequential, multi-agent architecture orchestrated by a main `OrchestratorAgent`. This design separates concerns and allows for modularity and scalability.

```
[ User Input: Company Name ]
           |
           v
+--------------------------+
|  OrchestratorAgent       |
|--------------------------|
| 1. Call Profiler Agent   |-----> [CompanyProfilerAgent] -> (Find URL via Search, Fetch & Summarize Content)
| 2. Call Personnel Agent  |-----> [KeyPersonnelAgent]  -> (Find 'Team' page on site, Extract People)
| 3. Call Needs Agent      |-----> [NeedsAnalysisAgent] -> (Infer Needs from Profile & People)
| 4. Call Briefing Agent   |-----> [BriefingGeneratorAgent] -> (Compile Final Structured Report)
|                          |
+--------------------------+
           |
           v
[ Output: Sales Briefing ]
```

### Agent Roles:

-   **OrchestratorAgent:** The main entry point and coordinator. It manages the flow of data between the specialized agents.
-   **CompanyProfilerAgent:** Responsible for finding the official company URL (via a search tool) and generating a concise summary of the company's business and mission from its web content.
-   **KeyPersonnelAgent:** Intelligently scrapes the company website to find "About Us" or "Leadership" pages and extracts the names and titles of key personnel.
-   **NeedsAnalysisAgent:** Acts as the "brain" of the operation. It analyzes the company profile and personnel list to infer potential business needs, pain points, and sales opportunities.
-   **BriefingGeneratorAgent:** The final step. It takes all the structured data from the previous agents and synthesizes it into a polished, actionable intelligence report for a sales team.

## Key Concepts Demonstrated

This project applies several key concepts from the AI Agents course:

-   **Multi-Agent System:** Utilizes a team of specialized agents, each with a distinct role, orchestrated in a sequence to solve a complex problem.
-   **Tools:** Integrates both custom-built tools (`fetch_web_content`) and external, third-party libraries (`googlesearch-python`) to interact with the outside world.
-   **Sessions & Memory:** Manages state within a single workflow by passing a `session_data` dictionary between agents, demonstrating short-term memory and stateful execution.
-   **Context Engineering:** Employs advanced prompt engineering, instructing the LLM to perform specific tasks (e.g., summarization, JSON generation) and handle edge cases (e.g., what to do when no information is found).
-   **Robustness & Error Handling:** The system is designed to handle failures gracefully, such as when a website is unreachable or a search tool fails, and still produce the best possible output.

## Setup and Installation

1.  **Clone the repository and navigate to the project directory:**
    ```bash
    git clone <repository_url>
    cd SalesLeadAgent
    ```

2.  **Create and activate a Python virtual environment:**
    ```bash
    python -m venv venv
    # On Windows:
    .\venv\Scripts\activate
    # On macOS/Linux:
    source venv/bin/activate
    ```

3.  **Install required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Gemini API Key:**
    It is strongly recommended to set your API key as an environment variable named `GOOGLE_API_KEY`. The script will use this variable if it exists. If not, it will fall back to the hardcoded key in the agent files (for demonstration purposes only).

## Usage

The script is fully self-contained and can be run from the command line.

**Mode 1: Automatic Search (Recommended, but may be unreliable)**

Provide only the company name. The agent will attempt to find the URL via Google Search.

```bash
python orchestrator_agent.py "NVIDIA"
```

**Mode 2: Direct URL (Most Reliable)**

Provide the company name and a known URL to bypass the search step.

```bash
python orchestrator_agent.py "字节跳动" "https://www.bytedance.com"
```

## Known Limitations

-   **Search Reliability:** The `googlesearch-python` library relies on web scraping and can be unreliable or blocked by Google. For a production-grade application, this should be replaced with an official, paid Google Search API.
-   **Web Scraping:** Many modern websites employ anti-scraping measures. The `requests`-based web scraper may be blocked (e.g., with a 403 Forbidden error) by some sites.
-   **Character Encoding:** The Windows terminal may not display non-ASCII characters (like Chinese) correctly in the command-line output. This is a display issue and does not affect the agent's internal processing.

## Future Enhancements

-   Integrate an official Google Custom Search API for reliable URL discovery.
-   Use a more advanced web scraping solution (e.g., Selenium or Playwright) to handle JavaScript-heavy sites and bypass more anti-scraping measures.
-   Implement a proper database for session management and to store historical briefing data.
-   Develop a simple web interface (e.g., using Flask or FastAPI) to interact with the agent.