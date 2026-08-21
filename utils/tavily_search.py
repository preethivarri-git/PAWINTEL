import os
from dotenv import load_dotenv
from tavily import TavilyClient


# Load environment variables
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError(
        "TAVILY_API_KEY not found. "
        "Make sure your .env file contains the Tavily API key."
    )


# Initialize Tavily client
tavily_client = TavilyClient(api_key=TAVILY_API_KEY)


def search_pet_health(pet, breed, symptoms):
    """
    Search the web for relevant veterinary information
    based on the pet type, breed, and reported symptoms.
    """

    query = f"""
Trusted veterinary information for a {breed} {pet}
experiencing these symptoms: {symptoms}

Prioritize information from:
veterinary hospitals,
veterinary universities,
veterinary schools,
animal health organizations,
and licensed veterinary professionals.

Focus on:
possible causes,
common conditions,
warning signs,
severity,
emergency symptoms,
and when veterinary attention is recommended.

Avoid:
social media,
forums,
YouTube,
user-generated content,
and websites without veterinary expertise.
"""

    response = tavily_client.search(
        query=query,
        max_results=5
    )

    results = response.get("results", [])

    return results