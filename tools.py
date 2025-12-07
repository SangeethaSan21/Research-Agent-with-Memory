import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

class SearchTool:
    def __init__(self):
        self.client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    
    def search(self, query: str, max_results: int = 5) -> dict:
        """
        Search the web using Tavily
        
        Args:
            query: Search query string
            max_results: Number of results to return
            
        Returns:
            dict with search results
        """
        try:
            print(f"🔍 Searching for: {query}")
            results = self.client.search(
                query=query,
                max_results=max_results,
                search_depth="basic"
            )
            
            # Format results
            formatted_results = []
            for result in results.get('results', []):
                formatted_results.append({
                    'title': result.get('title', ''),
                    'url': result.get('url', ''),
                    'content': result.get('content', '')
                })
            
            print(f"✅ Found {len(formatted_results)} results")
            return {
                'success': True,
                'results': formatted_results,
                'query': query
            }
            
        except Exception as e:
            print(f"❌ Search error: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'query': query
            }

# Test the tool
if __name__ == "__main__":
    tool = SearchTool()
    result = tool.search("What is Python programming?", max_results=3)
    print("\nSearch Results:")
    for r in result['results']:
        print(f"- {r['title']}")