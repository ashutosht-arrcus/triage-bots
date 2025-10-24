#!/usr/bin/env python3
"""
Command-line tool to query Ollama LLM directly.
Usage: python3 query_llm.py "Your question here"
       python3 query_llm.py --file output.txt --context "Bond interface issue"
"""

import sys
import argparse
from triage.llm_analyzer import LLMAnalyzer, test_ollama_connection


def main():
    parser = argparse.ArgumentParser(
        description='Query Ollama LLM for network troubleshooting analysis'
    )
    parser.add_argument(
        'query',
        nargs='?',
        help='Question or prompt to send to the LLM'
    )
    parser.add_argument(
        '--file', '-f',
        help='File containing command output to analyze'
    )
    parser.add_argument(
        '--context', '-c',
        default='',
        help='Additional context about the issue'
    )
    parser.add_argument(
        '--model', '-m',
        default='gemma:2b',
        help='Ollama model to use (default: gemma:2b)'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test Ollama connection'
    )
    
    args = parser.parse_args()
    
    # Test connection if requested
    if args.test:
        success, message = test_ollama_connection(args.model)
        print(message)
        sys.exit(0 if success else 1)
    
    # Initialize analyzer
    analyzer = LLMAnalyzer(model=args.model)
    
    # Handle file input
    if args.file:
        try:
            with open(args.file, 'r') as f:
                content = f.read()
            
            print(f"📄 Analyzing file: {args.file}")
            if args.context:
                print(f"📝 Context: {args.context}")
            print("\n" + "="*60)
            
            result = analyzer.analyze_interface_output(content, context=args.context)
            print(result)
            print("="*60)
            
        except FileNotFoundError:
            print(f"❌ Error: File '{args.file}' not found")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            sys.exit(1)
    
    # Handle direct query
    elif args.query:
        print(f"🤖 Querying {args.model}...")
        print("="*60)
        result = analyzer.query_ollama(args.query)
        print(result)
        print("="*60)
    
    else:
        # Interactive mode
        print(f"🤖 Interactive LLM Query Mode (model: {args.model})")
        print("Type your question or 'exit' to quit")
        print("="*60)
        
        while True:
            try:
                query = input("\n❓ Query: ").strip()
                
                if query.lower() in ['exit', 'quit', 'q']:
                    print("Goodbye!")
                    break
                
                if not query:
                    continue
                
                print("\n💭 Thinking...")
                result = analyzer.query_ollama(query)
                print("\n📊 Response:")
                print("-"*60)
                print(result)
                print("-"*60)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
