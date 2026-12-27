import os

from dotenv import load_dotenv
from tavily import TavilyClient


# Load environment variables without creating the API client at import time.
load_dotenv()

_tavily_client = None


def _get_tavily_client():
    """Create the Tavily client only when web research is requested."""
    global _tavily_client

    if _tavily_client is None:
        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise RuntimeError(
                "Tavily API key not found. Add TAVILY_API_KEY to your .env file."
            )

        _tavily_client = TavilyClient(api_key=api_key)

    return _tavily_client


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

    response = _get_tavily_client().search(
        query=query,
        max_results=5
    )

    return response.get("results", [])
