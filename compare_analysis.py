#!/usr/bin/env python3
"""
Compare rule-based analysis vs LLM analysis side-by-side.
Useful for understanding the strengths of each approach.
"""

from triage.analyzer import InterfaceAnalyzer
from triage.llm_analyzer import LLMAnalyzer


def print_section(title, content, width=70):
    """Print a formatted section."""
    print("\n" + "="*width)
    print(f"  {title}")
    print("="*width)
    if isinstance(content, list):
        for item in content:
            print(f"  {item}")
    else:
        print(content)
    print("="*width)


def compare_analyses(outputs, issue_summary="", issue_details=""):
    """
    Run both rule-based and LLM analysis and display results side-by-side.
    
    Args:
        outputs: List of command outputs to analyze
        issue_summary: Brief issue description
        issue_details: Detailed issue description
    """
    print("\n" + "🔍"*35)
    print("DUAL ANALYSIS COMPARISON")
    print("🔍"*35)
    
    if issue_summary:
        print(f"\n📋 Issue Summary: {issue_summary}")
    if issue_details:
        print(f"📝 Issue Details: {issue_details}")
    
    print("\n" + "-"*70)
    print("Analyzing with both methods...")
    print("-"*70)
    
    # Rule-based analysis
    print("\n⚡ Running Rule-Based Analysis (Fast, Pattern-Matching)...")
    rule_analyzer = InterfaceAnalyzer()
    rule_findings = rule_analyzer.analyze_all_outputs(outputs)
    
    # LLM analysis
    print("🤖 Running LLM Analysis (AI-Powered, Contextual)...")
    context = f"{issue_summary} - {issue_details}" if issue_summary else ""
    llm_analyzer = LLMAnalyzer()
    llm_result = llm_analyzer.analyze_multiple_outputs(outputs, issue_summary=context)
    
    # Display results
    print("\n" + "█"*70)
    print("ANALYSIS RESULTS")
    print("█"*70)
    
    # Rule-based results
    print_section("RULE-BASED ANALYSIS", "", width=70)
    
    if rule_findings.get('summary'):
        print("\n📊 Summary:")
        for finding in rule_findings['summary']:
            print(f"  {finding}")
    
    if rule_findings.get('interface_analysis'):
        print("\n🔌 Interface Issues:")
        for finding in rule_findings['interface_analysis']:
            print(f"  • {finding}")
    
    if rule_findings.get('lacp_analysis'):
        print("\n🔗 LACP Issues:")
        for finding in rule_findings['lacp_analysis']:
            print(f"  • {finding}")
    
    if rule_findings.get('link_analysis'):
        print("\n📡 Link Issues:")
        for finding in rule_findings['link_analysis']:
            print(f"  • {finding}")
    
    print("\n" + "="*70)
    
    # LLM results
    print_section("LLM ANALYSIS (Gemma-2b)", "", width=70)
    print(llm_result)
    print("="*70)
    
    # Comparison summary
    print("\n" + "💡"*35)
    print("COMPARISON SUMMARY")
    print("💡"*35)
    print("""
┌─────────────────────┬──────────────────────┬──────────────────────┐
│ Aspect              │ Rule-Based           │ LLM-Based            │
├─────────────────────┼──────────────────────┼──────────────────────┤
│ Speed               │ ⚡ Instant           │ 🐢 2-10 seconds      │
│ Accuracy            │ ✅ 100% for known    │ ✅ Good with context │
│ Known Issues        │ ✅ Excellent         │ ✅ Good              │
│ Unknown Issues      │ ❌ Misses novel      │ ✅ Can identify      │
│ Context Awareness   │ ❌ Limited           │ ✅ Excellent         │
│ Recommendations     │ ❌ Generic           │ ✅ Specific          │
│ Relationships       │ ❌ Single output     │ ✅ Multi-output      │
│ Resource Usage      │ ⚡ Minimal           │ 🔋 Moderate         │
└─────────────────────┴──────────────────────┴──────────────────────┘

💡 Best Practice: Use both! Rule-based catches known issues instantly,
   while LLM provides contextual insights and handles novel scenarios.
    """)


def run_example():
    """Run a sample comparison with test data."""
    print("Running example comparison with sample interface output...\n")
    
    sample_outputs = [
        """interface bond0
  enabled true
  admin-status up
  oper-status down
  in-errors 0
  out-errors 150
  in-discards 45
  out-discards 0
  counters in-pkts 0
  counters out-pkts 0
  ethernet state port-speed SPEED_UNKNOWN
  fec-corrected-errors 0
  fec-uncorrected-errors 25""",
        
        """bond0: <NO-CARRIER,BROADCAST,MULTICAST,MASTER,UP> mtu 1500
    link/ether 00:1b:21:a1:b2:c3 brd ff:ff:ff:ff:ff:ff
    bond mode: 802.3ad
    bond miimon: 100
    state DOWN"""
    ]
    
    compare_analyses(
        outputs=sample_outputs,
        issue_summary="Bond interface not coming up",
        issue_details="Bond interface configured but remains in oper-down state with no carrier"
    )


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--example":
        run_example()
    else:
        print("Usage: python3 compare_analysis.py --example")
        print("\nOr import and use in your own code:")
        print("  from compare_analysis import compare_analyses")
        print("  compare_analyses(outputs=['output1', 'output2'], issue_summary='...')")
