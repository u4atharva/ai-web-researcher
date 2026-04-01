# Autonomous AI Web Researcher

An Agentic AI script built natively with the `google-genai` Python SDK that uses tools to search the web and scrape content completely for free. No paid search APIs are required!

## How It Works
Instead of using a predefined knowledge base or paid Google/Bing APIs, this agent connects to **DuckDuckGo** (using the free `duckduckgo-search` library) to browse live internet results and uses **BeautifulSoup** to read the contents of URLs it finds interesting. 

The LLM is given two Tools:
1. `search_web(query)`: Uses DuckDuckGo to find 5 relevant links.
2. `scrape_url(url)`: Visits the actual URL and reads the text (acting like a human reading an article).

The model decides when to search, loops multiple times if needed, and writes a comprehensive final report with citations.

## Setup Instructions

1. Clone this repository.
2. Create python virtual environment and install packages:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Copy your Gemini API key to a `.env` file:
   ```bash
   echo "GEMINI_API_KEY=your_actual_key" > .env
   ```
   *Note: Gemini free tier allows you to use `gemini-2.5-flash` natively! Get a key at Google AI Studio.*


## Usage
Run the script natively and follow the interactive prompts!

```bash
python researcher.py
```
Or append your topic directly:
```bash
python researcher.py "What were the major announcements at the last Apple Event?"
```

## Architecture
This uses the classic **ReAct (Reason + Act)** Loop. The agent thinks, requests a tool (like running a search), observes the tool's text output, decides if it needs to scrape deeper, and eventually outputs a final answer.
