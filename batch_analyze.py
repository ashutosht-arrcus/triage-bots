#!/usr/bin/env python3
"""
Batch analyze multiple command output files using LLM.
Useful when you have multiple files to analyze at once.

Usage:
    python3 batch_analyze.py file1.txt file2.txt file3.txt
    python3 batch_analyze.py outputs/*.txt --context "Interface flapping"
"""

import sys
import os
import argparse
from pathlib import Path
from triage.llm_analyzer import LLMAnalyzer
from triage.analyzer import InterfaceAnalyzer


def analyze_files(file_paths, context="", use_llm=True, use_rules=True):
    """
    Analyze multiple files and generate a comprehensive report.
    
    Args:
        file_paths: List of file paths to analyze
        context: Additional context about the issue
        use_llm: Whether to use LLM analysis
        use_rules: Whether to use rule-based analysis
    """
    print("\n" + "📁"*35)
    print(f"BATCH ANALYSIS: {len(file_paths)} file(s)")
    print("📁"*35)
    
    # Read all files
    outputs = []
    for file_path in file_paths:
        try:
            with open(file_path, 'r') as f:
                content = f.read()
                outputs.append({
                    'file': file_path,
                    'content': content
                })
                print(f"✅ Loaded: {file_path} ({len(content)} bytes)")
        except Exception as e:
            print(f"❌ Failed to load {file_path}: {e}")
    
    if not outputs:
        print("\n❌ No files successfully loaded. Exiting.")
        return
    
    print(f"\n📊 Analyzing {len(outputs)} output(s)...")
    print("-"*70)
    
    # Rule-based analysis
    if use_rules:
        print("\n⚡ Rule-Based Analysis")
        print("="*70)
        rule_analyzer = InterfaceAnalyzer()
        
        for idx, output_data in enumerate(outputs, 1):
            print(f"\n📄 File {idx}: {os.path.basename(output_data['file'])}")
            print("-"*70)
            
            findings = rule_analyzer.analyze_show_interface(output_data['content'])
            for finding in findings:
                print(f"  • {finding}")
    
    # LLM analysis
    if use_llm:
        print("\n\n🤖 LLM Analysis (Comprehensive)")
        print("="*70)
        
        llm_analyzer = LLMAnalyzer()
        
        # Combine all outputs for comprehensive analysis
        all_contents = [o['content'] for o in outputs]
        
        # Add file information to context
        file_info = "\n".join([
            f"File {i+1}: {os.path.basename(o['file'])}" 
            for i, o in enumerate(outputs)
        ])
        
        full_context = f"{context}\n\nFiles analyzed:\n{file_info}" if context else file_info
        
        result = llm_analyzer.analyze_multiple_outputs(
            all_contents,
            issue_summary=full_context
        )
        
        print(result)
        print("="*70)
    
    # Summary
    print("\n" + "✅"*35)
    print("BATCH ANALYSIS COMPLETE")
    print("✅"*35)
    print(f"\nAnalyzed {len(outputs)} file(s)")
    if context:
        print(f"Context: {context}")


def main():
    parser = argparse.ArgumentParser(
        description='Batch analyze multiple command output files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze multiple files
  %(prog)s output1.txt output2.txt output3.txt
  
  # Analyze with context
  %(prog)s *.txt --context "Bond interface flapping issue"
  
  # LLM only (skip rule-based)
  %(prog)s output*.txt --llm-only
  
  # Rule-based only (skip LLM)
  %(prog)s output*.txt --rules-only
        """
    )
    
    parser.add_argument(
        'files',
        nargs='+',
        help='Files to analyze'
    )
    parser.add_argument(
        '--context', '-c',
        default='',
        help='Additional context about the issue'
    )
    parser.add_argument(
        '--llm-only',
        action='store_true',
        help='Only run LLM analysis (skip rule-based)'
    )
    parser.add_argument(
        '--rules-only',
        action='store_true',
        help='Only run rule-based analysis (skip LLM)'
    )
    parser.add_argument(
        '--model', '-m',
        default='gemma:2b',
        help='LLM model to use (default: gemma:2b)'
    )
    
    args = parser.parse_args()
    
    # Determine which analyses to run
    use_llm = not args.rules_only
    use_rules = not args.llm_only
    
    # Validate files exist
    valid_files = []
    for file_path in args.files:
        if os.path.isfile(file_path):
            valid_files.append(file_path)
        else:
            print(f"⚠️  Warning: File not found: {file_path}")
    
    if not valid_files:
        print("❌ No valid files found. Exiting.")
        sys.exit(1)
    
    # Run analysis
    analyze_files(
        file_paths=valid_files,
        context=args.context,
        use_llm=use_llm,
        use_rules=use_rules
    )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("Usage: python3 batch_analyze.py file1.txt file2.txt [file3.txt ...]")
        print("       python3 batch_analyze.py --help")
        print("\nExample:")
        print("       python3 batch_analyze.py outputs/*.txt --context 'Interface issue'")
        sys.exit(0)
    
    main()
