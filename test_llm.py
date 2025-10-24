#!/usr/bin/env python3
"""
Quick test script to verify Ollama integration works correctly.
"""

from triage.llm_analyzer import LLMAnalyzer, test_ollama_connection

def main():
    print("Testing Ollama Connection...")
    print("="*60)
    
    # Test connection
    success, message = test_ollama_connection()
    print(message)
    print()
    
    if not success:
        print("⚠️ Please make sure Ollama is running:")
        print("   1. Run: ollama serve")
        print("   2. Verify gemma:2b is installed: ollama list")
        print("   3. If not installed: ollama pull gemma:2b")
        return
    
    # Test analysis
    print("\n" + "="*60)
    print("Testing LLM Analysis...")
    print("="*60)
    
    analyzer = LLMAnalyzer()
    
    # Sample interface output
    test_output = """interface bond0
  enabled true
  admin-status up
  oper-status down
  in-errors 0
  out-errors 150
  in-discards 45
  counters in-pkts 0
  counters out-pkts 0
  ethernet state port-speed SPEED_UNKNOWN"""
    
    print("\nSample Interface Output:")
    print("-" * 40)
    print(test_output)
    print("-" * 40)
    
    print("\n🤖 Querying Gemma-2b for analysis...")
    result = analyzer.analyze_interface_output(
        test_output,
        context="Bond interface is not coming up after configuration"
    )
    
    print("\n📊 LLM Analysis Result:")
    print("="*60)
    print(result)
    print("="*60)
    
    print("\n✅ LLM integration test completed!")

if __name__ == "__main__":
    main()
