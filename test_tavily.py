from utils.tavily_search import search_pet_health


results = search_pet_health(
    pet="Dog",
    breed="Labrador Retriever",
    symptoms="vomiting and loss of appetite"
)


print("\n✅ Tavily research successful!\n")

for result in results:

    print("TITLE:", result.get("title"))
    print("URL:", result.get("url"))
    print("CONTENT:", result.get("content", "")[:300])
    print("-" * 70)