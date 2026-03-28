import os
import sys
import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

if not os.environ.get("GEMINI_API_KEY"):
    print("\n[ERROR] Missing GEMINI_API_KEY!")
    sys.exit(1)

client = genai.Client()

# ==========================================
# 1. DEFINE OUR TOOLS
# ==========================================

def search_web(query: str) -> str:
    """Searches the internet for a given query and returns URL links to top results. Use this when you need modern or real-time information."""
    print(f"\n[🔧 TOOL EXECUTION] Searching web for: '{query}'...")
    results = DDGS().text(query, max_results=5)
    
    formatted_results = []
    for r in results:
        formatted_results.append(f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}")
        
    return "\n---\n".join(formatted_results) if results else "No results found."

def scrape_url(url: str) -> str:
    """Scrapes the main text content from a given URL. Use this to read the full context of a webpage after searching for it."""
    print(f"\n[🔧 TOOL EXECUTION] Scraping url: '{url}'...")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Parse HTML and extract text
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.extract()
            
        text = soup.get_text(separator=' ', strip=True)
        # We limit to first 3000 chars to avoid overwhelming the context window of smaller models
        # though Gemini can handle 1M, we keep it tight for the tutorial.
        return text[:5000]
    except Exception as e:
        return f"Failed to scrape {url}: {e}"

# The agent's abilities
MY_TOOLS = [search_web, scrape_url]

# ==========================================
# 2. DEFINING THE AGENT LOOP
# ==========================================

def run_agent_loop(user_prompt: str):
    print(f"\n🗣️  YOUR PROMPT: {user_prompt}\n")
    print("Agent is thinking... (this might take a few moments as it browses the web!)")
    print("-" * 50)
    
    # Send the first message with tools enabled
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=user_prompt,
        config=types.GenerateContentConfig(
            tools=MY_TOOLS,
            temperature=0.2, # Low temp for factual responses
        ),
    )
    
    # The Loop
    while True:
        if response.function_calls:
            tool_responses = []
            
            for tool_call in response.function_calls:
                function_name = tool_call.name
                arguments = tool_call.args
                
                result = ""
                if function_name == "search_web":
                    result = search_web(query=arguments.get('query', ''))
                elif function_name == "scrape_url":
                    result = scrape_url(url=arguments.get('url', ''))
                else:
                    result = f"Error: Tool '{function_name}' not found."
                
                tool_responses.append(
                    types.Part.from_function_response(
                        name=function_name,
                        responses={"result": result}
                    )
                )

            # Feed tool results back to the model
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=tool_responses,
                config=types.GenerateContentConfig(tools=MY_TOOLS),
            )
            
        else:
            # We got our final answer!
            print("\n🤖 THE AI RESEARCHER'S FINAL REPORT:")
            print("===================================\n")
            print(response.text)
            break
            

if __name__ == "__main__":
    print("\n=== THE AUTONOMOUS WEB RESEARCHER ===")
    
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
    else:
        prompt = input("\nWhat topic would you like me to research? (e.g., 'Summarize the latest developments in Quantum Computing'):\n> ")
    
    run_agent_loop(prompt)
