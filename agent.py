import os
import json
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq
from tools import SearchTool
from memory import MemorySystem

load_dotenv()

class ResearchAgent:
    def __init__(self):
        self.groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.search_tool = SearchTool()
        self.memory = MemorySystem()
        self.model = "llama-3.3-70b-versatile"
        
        # Log file
        self.logs = []
        
        print("🤖 Research Agent initialized!")
    
    def log(self, phase: str, content: dict):
        """Log each phase of SPOAR"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "phase": phase,
            "content": content
        }
        self.logs.append(log_entry)
        print(f"\n{'='*60}")
        print(f"📝 {phase}")
        print(f"{'='*60}")
    
    def sense(self, user_question: str) -> dict:
        """
        SENSE: Understand the question and check memory
        """
        self.log("SENSE", {"user_question": user_question})
        
        print(f"❓ User Question: {user_question}")
        
        # Check memory for similar past questions
        print("\n🧠 Checking memory for similar questions...")
        similar_memories = self.memory.search_similar_memories(
            query=user_question,
            threshold=0.7,
            limit=3
        )
        
        sense_result = {
            "question": user_question,
            "similar_memories_found": len(similar_memories) > 0,
            "similar_memories": similar_memories,
            "memory_count": len(similar_memories)
        }
        
        if similar_memories:
            print(f"\n✅ Found {len(similar_memories)} similar memories!")
            for mem in similar_memories:
                print(f"  📌 {mem['question']} (similarity: {mem['similarity']:.2f})")
        else:
            print("\n📭 No similar memories found")
        
        return sense_result
    
    def plan(self, sense_result: dict) -> dict:
        """
        PLAN: Decide what actions to take
        """
        self.log("PLAN", sense_result)
        
        question = sense_result['question']
        has_memory = sense_result['similar_memories_found']
        
        # Use LLM to create a plan
        prompt = f"""You are a research planning assistant. 

User Question: {question}

Memory Available: {"Yes - found similar past answers" if has_memory else "No - this is a new question"}

Based on this, create a plan. Respond in JSON format:
{{
    "should_search_web": true/false,
    "should_use_memory": true/false,
    "reasoning": "explanation of the plan"
}}

Consider:
- If memory exists with high similarity (>0.7), we can use it but may still want fresh info
- If no memory, we must search the web
- For factual/current info, prefer web search
"""
        
        response = self.groq.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=self.model,
            temperature=0.3
        )
        
        # Parse plan
        try:
            plan_text = response.choices[0].message.content
            # Extract JSON from response
            if "```json" in plan_text:
                plan_text = plan_text.split("```json")[1].split("```")[0]
            elif "```" in plan_text:
                plan_text = plan_text.split("```")[1].split("```")[0]
            
            plan = json.loads(plan_text.strip())
        except:
            # Fallback plan
            plan = {
                "should_search_web": not has_memory,
                "should_use_memory": has_memory,
                "reasoning": "Default plan based on memory availability"
            }
        
        print(f"\n🎯 PLAN:")
        print(f"  Search Web: {plan['should_search_web']}")
        print(f"  Use Memory: {plan['should_use_memory']}")
        print(f"  Reasoning: {plan['reasoning']}")
        
        plan['sense_result'] = sense_result
        return plan
    
    def act(self, plan: dict) -> dict:
        """
        ACT: Execute the plan (search web, retrieve memory)
        """
        self.log("ACT", {"plan": plan})
        
        results = {
            "web_results": None,
            "memory_results": None
        }
        
        # Execute web search if planned
        if plan['should_search_web']:
            print("\n🔍 Executing web search...")
            question = plan['sense_result']['question']
            search_results = self.search_tool.search(question, max_results=3)
            results['web_results'] = search_results
            
            if search_results['success']:
                print(f"✅ Found {len(search_results['results'])} web results")
        
        # Retrieve memory if planned
        if plan['should_use_memory']:
            print("\n🧠 Using memory results...")
            results['memory_results'] = plan['sense_result']['similar_memories']
            print(f"✅ Using {len(results['memory_results'])} memory entries")
        
        return results
    
    def reflect(self, question: str, act_results: dict) -> str:
        """
        REFLECT: Synthesize information and generate final answer
        """
        self.log("REFLECT", {"question": question, "act_results": act_results})
        
        print("\n💭 Synthesizing information...")
        
        # Build context for LLM
        context = "Available Information:\n\n"
        
        # Add web search results
        if act_results['web_results'] and act_results['web_results']['success']:
            context += "=== Web Search Results ===\n"
            for i, result in enumerate(act_results['web_results']['results'], 1):
                context += f"\n{i}. {result['title']}\n"
                context += f"   {result['content'][:300]}...\n"
        
        # Add memory results
        if act_results['memory_results']:
            context += "\n=== Past Memories (Similar Questions) ===\n"
            for i, mem in enumerate(act_results['memory_results'], 1):
                context += f"\n{i}. Previous Q: {mem['question']}\n"
                context += f"   Previous A: {mem['answer'][:200]}...\n"
                context += f"   (Similarity: {mem['similarity']:.2f})\n"
        
        # Generate answer using LLM
        prompt = f"""You are a helpful research assistant. Based on the available information, answer the user's question accurately and concisely.

User Question: {question}

{context}

Provide a clear, accurate answer. If using information from sources, synthesize it naturally. Keep the answer focused and informative (2-4 paragraphs).

Answer:"""
        
        response = self.groq.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=self.model,
            temperature=0.7
        )
        
        answer = response.choices[0].message.content
        
        print("\n✨ Generated Answer:")
        print(f"{answer[:200]}...")
        
        # Store in memory
        print("\n💾 Storing answer in memory...")
        self.memory.store_memory(question, answer)
        
        return answer
    
    def run(self, user_question: str) -> str:
        """
        Main SPOAR loop
        """
        print("\n" + "🚀" * 30)
        print("STARTING RESEARCH AGENT")
        print("🚀" * 30)
        
        # SPOAR Loop
        sense_result = self.sense(user_question)
        plan = self.plan(sense_result)
        act_results = self.act(plan)
        answer = self.reflect(user_question, act_results)
        
        print("\n" + "✅" * 30)
        print("AGENT COMPLETED")
        print("✅" * 30)
        
        return answer
    
    def save_logs(self, filename: str = "agent_logs.json"):
        """Save logs to file"""
        os.makedirs("logs", exist_ok=True)
        filepath = os.path.join("logs", filename)
        
        with open(filepath, 'w') as f:
            json.dump(self.logs, f, indent=2)
        
        print(f"\n📄 Logs saved to: {filepath}")


# Test the agent
if __name__ == "__main__":
    agent = ResearchAgent()
    
    # Test Question 1
    print("\n" + "="*60)
    print("TEST 1: Basic Question")
    print("="*60)
    answer1 = agent.run("What is machine learning?")
    print("\n📋 FINAL ANSWER:")
    print(answer1)
    agent.save_logs("test1_machine_learning.json")
    
    # Test Question 2 (should use memory)
    print("\n\n" + "="*60)
    print("TEST 2: Similar Question (Testing Memory)")
    print("="*60)
    agent.logs = []  # Clear logs for new test
    answer2 = agent.run("Tell me about machine learning")
    print("\n📋 FINAL ANSWER:")
    print(answer2)
    agent.save_logs("test2_machine_learning_memory.json")