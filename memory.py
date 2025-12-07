import os
import json
import math
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client
from sentence_transformers import SentenceTransformer

load_dotenv()

class MemorySystem:
    def __init__(self):
        # Initialize Supabase
        self.supabase: Client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_KEY")
        )
        
        # Initialize local embedding model (FREE!)
        print("🔄 Loading embedding model (first time may take a minute)...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        # This model creates 384-dimensional embeddings
        
        print("✅ Memory system initialized")
    
    def generate_embedding(self, text: str) -> list:
        """
        Generate embedding vector for text using local model
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats (embedding vector)
        """
        try:
            embedding = self.embedding_model.encode(text)
            return embedding.tolist()  # Convert numpy array to list
        except Exception as e:
            print(f"❌ Embedding error: {str(e)}")
            return None
    
    def store_memory(self, question: str, answer: str) -> bool:
        """
        Store a Q&A pair in memory with embedding
        
        Args:
            question: User's question
            answer: Agent's answer
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"💾 Storing memory: {question[:50]}...")
            
            # Generate embedding for the question
            embedding = self.generate_embedding(question)
            if not embedding:
                return False
            
            # Store in Supabase
            data = {
                'question': question,
                'answer': answer,
                'embedding': embedding
            }
            
            result = self.supabase.table('memories').insert(data).execute()
            
            print(f"✅ Memory stored (ID: {result.data[0]['id']})")
            return True
            
        except Exception as e:
            print(f"❌ Storage error: {str(e)}")
            return False
    
    def search_similar_memories(self, query: str, threshold: float = 0.7, limit: int = 3) -> list:
        """
        Search for similar past questions using semantic search
        
        Args:
            query: Current question
            threshold: Similarity threshold (0-1, higher = more similar)
            limit: Max number of results
            
        Returns:
            List of similar memories
        """
        try:
            print(f"🔍 Searching memories for: {query[:50]}...")
            
            # Generate embedding for query
            query_embedding = self.generate_embedding(query)
            if not query_embedding:
                return []
            
            # Get all memories from database
            response = self.supabase.table('memories').select('*').execute()
            
            if not response.data:
                print("📭 No memories found")
                return []
            
            # Calculate cosine similarity for each memory
            similar_memories = []
            for memory in response.data:
                if memory.get('embedding'):
                    # Parse embedding if it's a string
                    mem_embedding = memory['embedding']
                    if isinstance(mem_embedding, str):
                        # Remove brackets and parse
                        mem_embedding = json.loads(mem_embedding)
                    
                    similarity = self._cosine_similarity(
                        query_embedding, 
                        mem_embedding
                    )
                    
                    if similarity >= threshold:
                        similar_memories.append({
                            'question': memory['question'],
                            'answer': memory['answer'],
                            'similarity': similarity,
                            'created_at': memory['created_at']
                        })
            
            # Sort by similarity (highest first)
            similar_memories.sort(key=lambda x: x['similarity'], reverse=True)
            similar_memories = similar_memories[:limit]
            
            print(f"✅ Found {len(similar_memories)} similar memories")
            for mem in similar_memories:
                print(f"  - Similarity: {mem['similarity']:.2f} | Q: {mem['question'][:50]}...")
            
            return similar_memories
            
        except Exception as e:
            print(f"❌ Search error: {str(e)}")
            import traceback
            traceback.print_exc()  # Print full error for debugging
            return []
    
    def _cosine_similarity(self, vec1: list, vec2: list) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(b * b for b in vec2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def get_all_memories(self) -> list:
        """Get all stored memories"""
        try:
            response = self.supabase.table('memories').select('question, answer, created_at').execute()
            return response.data
        except Exception as e:
            print(f"❌ Error fetching memories: {str(e)}")
            return []


# Test the memory system
if __name__ == "__main__":
    memory = MemorySystem()
    
    # Test 1: Store a memory
    print("\n=== Test 1: Store Memory ===")
    success = memory.store_memory(
        question="What is Python?",
        answer="Python is a high-level programming language known for its simplicity and readability."
    )
    print(f"Storage success: {success}")
    
    # Test 2: Store another memory
    print("\n=== Test 2: Store Another Memory ===")
    success2 = memory.store_memory(
        question="How do I learn JavaScript?",
        answer="Start with basics like variables, functions, and DOM manipulation. Practice with small projects."
    )
    print(f"Storage success: {success2}")
    
    # Test 3: Search for similar question
    print("\n=== Test 3: Search Similar Memories ===")
    similar = memory.search_similar_memories(
        query="Tell me about Python programming",
        threshold=0.5  # Lower threshold for better matching
    )
    
    if similar:
        print("\n✨ Found similar memories:")
        for mem in similar:
            print(f"\n🎯 Similarity: {mem['similarity']:.2f}")
            print(f"Q: {mem['question']}")
            print(f"A: {mem['answer'][:100]}...")
    else:
        print("No similar memories found")
    
    # Test 4: Get all memories
    print("\n=== Test 4: All Memories ===")
    all_memories = memory.get_all_memories()
    print(f"Total memories: {len(all_memories)}")
    for i, mem in enumerate(all_memories, 1):
        print(f"\n{i}. Q: {mem['question']}")
        print(f"   A: {mem['answer'][:80]}...")