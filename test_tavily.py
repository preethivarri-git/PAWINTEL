import os
from dotenv import load_dotenv
from tavily import TavilyClient

# Load API key from .env
load_dotenv()

api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    print("❌ Tavily API key not found.")
    print("Check your .env file.")
    exit()

print("✅ Tavily API key loaded.")

# Connect to Tavily
client = TavilyClient(api_key=api_key)

# Simple test search
response = client.search(
    query="dog vomiting veterinary",
    max_results=3
)

print("\n✅ Tavily search successful!\n")

for result in response["results"]:
    print("Title:", result.get("title"))
    print("URL:", result.get("url"))
    print("Content:", result.get("content", "")[:200])
    print("-" * 60)