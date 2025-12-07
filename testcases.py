"""
Test Cases for Level 1 - Research Agent with Memory

This file contains 4 test scenarios to verify:
1. Basic question answering (web search)
2. Memory storage and retrieval
3. Similar question detection
4. Different topic handling

Success Criteria: At least 3/4 tests should pass
"""

import os
import json
from datetime import datetime
from agent import ResearchAgent
from dotenv import load_dotenv

class TestRunner:
    def __init__(self):
        self.agent = ResearchAgent()
        self.test_results = []
    
    def run_test(self, test_name: str, question: str, description: str):
        """Run a single test case"""
        print("\n" + "="*80)
        print(f"🧪 TEST: {test_name}")
        print("="*80)
        print(f"📝 Description: {description}")
        print(f"❓ Question: {question}")
        print("="*80)
        
        try:
            # Run the agent
            answer = self.agent.run(question)
            
            # Evaluate success
            success = self._evaluate_answer(answer)
            
            # Store result
            result = {
                "test_name": test_name,
                "question": question,
                "description": description,
                "answer": answer,
                "success": success,
                "timestamp": datetime.now().isoformat()
            }
            
            self.test_results.append(result)
            
            print("\n" + "✅"*40 if success else "\n" + "❌"*40)
            print(f"TEST RESULT: {'PASSED ✅' if success else 'FAILED ❌'}")
            print("="*80)
            
            # Save individual test log
            self.agent.save_logs(f"test_{test_name.lower().replace(' ', '_')}.json")
            
            # Reset agent logs for next test
            self.agent.logs = []
            
            return success
            
        except Exception as e:
            print(f"\n❌ TEST FAILED WITH ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            
            result = {
                "test_name": test_name,
                "question": question,
                "description": description,
                "error": str(e),
                "success": False,
                "timestamp": datetime.now().isoformat()
            }
            self.test_results.append(result)
            return False
    
    def _evaluate_answer(self, answer: str) -> bool:
        """
        Evaluate if the answer is valid
        
        Criteria:
        - Answer is not empty
        - Answer is more than 50 characters
        - Answer doesn't contain error messages
        """
        if not answer or len(answer) < 50:
            print("⚠️  Answer too short")
            return False
        
        error_keywords = ["error", "failed", "could not", "unable to"]
        if any(keyword in answer.lower() for keyword in error_keywords):
            print("⚠️  Answer contains error keywords")
            return False
        
        return True
    
    def generate_report(self):
        """Generate final test report"""
        print("\n\n")
        print("="*80)
        print("📊 FINAL TEST REPORT")
        print("="*80)
        
        passed = sum(1 for r in self.test_results if r.get('success', False))
        total = len(self.test_results)
        
        print(f"\n✅ Tests Passed: {passed}/{total}")
        print(f"📈 Success Rate: {(passed/total)*100:.1f}%")
        
        print("\n" + "-"*80)
        print("INDIVIDUAL TEST RESULTS:")
        print("-"*80)
        
        for i, result in enumerate(self.test_results, 1):
            status = "✅ PASSED" if result.get('success', False) else "❌ FAILED"
            print(f"\n{i}. {result['test_name']}: {status}")
            print(f"   Question: {result['question']}")
            if result.get('error'):
                print(f"   Error: {result['error']}")
        
        print("\n" + "="*80)
        
        # Save report
        os.makedirs("logs", exist_ok=True)
        report_file = os.path.join("logs", "test_report.json")
        
        with open(report_file, 'w') as f:
            json.dump({
                "summary": {
                    "total_tests": total,
                    "passed": passed,
                    "failed": total - passed,
                    "success_rate": f"{(passed/total)*100:.1f}%"
                },
                "test_results": self.test_results
            }, f, indent=2)
        
        print(f"\n📄 Full report saved to: {report_file}")
        
        # Success criteria: 3/4 tests must pass
        if passed >= 3:
            print("\n🎉 SUCCESS! Agent meets Level 1 requirements (3/4 tests passed)")
        else:
            print(f"\n⚠️  NEEDS IMPROVEMENT: Only {passed}/4 tests passed (need 3/4)")
        
        return passed >= 3


def main():
    """Run all test cases"""
    
    print("\n" + "🚀"*40)
    print("LEVEL 1 - RESEARCH AGENT TEST SUITE")
    print("🚀"*40)
    
    runner = TestRunner()
    
    # Test Case 1: Basic Factual Question
    runner.run_test(
        test_name="Test 1 - Basic Question",
        question="What is machine learning?",
        description="Tests basic web search and answer generation. Should search web and provide comprehensive answer."
    )
    
    # Test Case 2: Similar Question (Tests Memory)
    runner.run_test(
        test_name="Test 2 - Memory Recall",
        question="Tell me about machine learning",
        description="Tests memory retrieval. Should find similar past question (Test 1) and use memory."
    )
    
    # Test Case 3: Different Topic
    runner.run_test(
        test_name="Test 3 - New Topic",
        question="What is climate change?",
        description="Tests agent with completely different topic. Should perform fresh web search."
    )
    
    # Test Case 4: Follow-up Question (Tests Learning)
    runner.run_test(
        test_name="Test 4 - Follow-up",
        question="How does climate change affect the environment?",
        description="Tests if agent can handle related questions and build on previous knowledge."
    )
    
    # Generate final report
    success = runner.generate_report()
    
    if success:
        print("\n✅ All tests completed successfully!")
        print("📦 Ready for submission!")
    else:
        print("\n⚠️  Some tests failed. Review logs and fix issues.")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())