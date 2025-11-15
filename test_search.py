# test_search.py
from googlesearch import search

query = "google official website"

print(f"Performing a search for: '{query}'")

try:
    # Get the first 3 results
    search_results = list(search(query, num_results=3, lang="en"))
    
    if search_results:
        print("\nSearch Results:")
        for i, result in enumerate(search_results):
            print(f"{i+1}: {result}")
    else:
        print("\nNo results returned from the search library.")
        
except Exception as e:
    print(f"\nAn error occurred during the search: {e}")
