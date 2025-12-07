import os
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

load_dotenv()

# Test Groq
print("Testing Groq...")
groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
response = groq.chat.completions.create(
    messages=[{"role": "user", "content": "Say 'Setup works!'"}],
    model="llama-3.3-70b-versatile",
)
print(f"✅ Groq: {response.choices[0].message.content}")

# Test Tavily
print("\nTesting Tavily...")
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
result = tavily.search("test query", max_results=1)
print(f"✅ Tavily: Found {len(result['results'])} results")

print("\n🎉 All connections working!")