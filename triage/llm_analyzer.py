"""
LLM-enhanced analyzer for interface command outputs.
Combines rule-based analysis with LLM insights using Ollama.
"""

import requests
import json
from typing import Dict, List, Optional


class LLMAnalyzer:
    """Uses locally-run LLM (via Ollama) to analyze network outputs."""
    
    def __init__(self, model: str = 'gemma:2b', ollama_url: str = 'http://localhost:11434'):
        """
        Initialize the LLM analyzer.
        
        Args:
            model: The Ollama model to use (default: gemma:2b)
            ollama_url: The Ollama API endpoint (default: http://localhost:11434)
        """
        self.model = model
        self.ollama_url = ollama_url
        self.api_endpoint = f"{ollama_url}/api/generate"
    
    def query_ollama(self, prompt: str, stream: bool = False) -> str:
        """
        Send a prompt to the local Ollama instance.
        
        Args:
            prompt: The prompt to send to the LLM
            stream: Whether to stream the response (default: False)
        
        Returns:
            The LLM's response as a string
        """
        try:
            payload = {
                'model': self.model,
                'prompt': prompt,
                'stream': stream
            }
            
            response = requests.post(self.api_endpoint, json=payload, timeout=120)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
        
        except requests.exceptions.ConnectionError:
            return "❌ Error: Could not connect to Ollama. Make sure Ollama is running (ollama serve)."
        except requests.exceptions.Timeout:
            return "❌ Error: Request to Ollama timed out."
        except Exception as e:
            return f"❌ Error querying LLM: {str(e)}"
    
    def analyze_interface_output(self, output: str, context: str = "") -> str:
        """
        Analyze interface command output using the LLM.
        
        Args:
            output: The command output to analyze
            context: Additional context about the issue
        
        Returns:
            LLM's analysis and recommendations
        """
        prompt = f"""You are a network troubleshooting expert. Analyze the following network interface output and identify any issues, errors, or potential problems.

Context: {context if context else "General interface troubleshooting"}

Command Output:
{output}

Please provide:
1. Key observations about the interface state
2. Any errors or warnings detected
3. Possible root causes
4. Recommended troubleshooting steps

Keep your response concise and actionable."""

        return self.query_ollama(prompt)
    
    def analyze_multiple_outputs(self, outputs: List[str], issue_summary: str = "") -> str:
        """
        Analyze multiple command outputs together for comprehensive troubleshooting.
        
        Args:
            outputs: List of command outputs
            issue_summary: Summary of the reported issue
        
        Returns:
            Comprehensive LLM analysis
        """
        # Combine outputs with separators
        combined_output = "\n\n--- Command Output ---\n".join(
            [f"Output {i+1}:\n{output}" for i, output in enumerate(outputs)]
        )
        
        prompt = f"""You are a chatbot designed to help user correlate the various command outputs, log snippets and configuration they provide.
        Command outputs will be propietary so their structure may not be standard linux outputs. There may be some linux command outputs too. You should keep this into account while analysing the information.
        Propietary command may contain terms like errors, failures, drops which are statistics. You should not consider them as errors unless they are non-zero.
        If the interface in question is a bond interface, you should look for lacp information in the outputs. If tcpdump captures are provided, you need to check if lacp packets are being sent and received.
        You should also look at linux command outputs in detail, which tell about link state, interface state, etc.
        You should also look at the master value in command outputs when interface in question is bond or if interface is a part of some network instance.


Issue: {issue_summary if issue_summary else "Interface troubleshooting"}

Multiple command outputs have been collected:

{combined_output}

Based on all the provided outputs:
Can you find the root cause or help user in troubleshooting the issue?



Keep your answers concise and direct. If you dont find anything concrete in the outputs, just say so.
Your output should be such that one can attach it to a JIRA report"""

        return self.query_ollama(prompt)
    
    def generate_summary(self, rule_based_findings: Dict, llm_analysis: str) -> str:
        """
        Generate a comprehensive summary combining rule-based and LLM analysis.
        
        Args:
            rule_based_findings: Dictionary of findings from rule-based analyzer
            llm_analysis: LLM's analysis results
        
        Returns:
            Formatted summary combining both approaches
        """
        summary = []
        summary.append("="*60)
        summary.append("COMPREHENSIVE ANALYSIS (Rule-Based + LLM)")
        summary.append("="*60)
        summary.append("")
        
        # Rule-based findings
        summary.append("--- Rule-Based Analysis ---")
        if rule_based_findings.get('summary'):
            for finding in rule_based_findings['summary']:
                summary.append(finding)
        
        if rule_based_findings.get('interface_analysis'):
            summary.append("\nInterface Issues:")
            for finding in rule_based_findings['interface_analysis']:
                summary.append(f"  • {finding}")
        
        if rule_based_findings.get('lacp_analysis'):
            summary.append("\nLACP Issues:")
            for finding in rule_based_findings['lacp_analysis']:
                summary.append(f"  • {finding}")
        
        if rule_based_findings.get('link_analysis'):
            summary.append("\nLink Issues:")
            for finding in rule_based_findings['link_analysis']:
                summary.append(f"  • {finding}")
        
        summary.append("")
        summary.append("--- LLM Analysis (Gemma-2b) ---")
        summary.append(llm_analysis)
        summary.append("")
        summary.append("="*60)
        
        return "\n".join(summary)


# Convenience function for quick testing
def test_ollama_connection(model: str = 'gemma:2b'):
    """
    Test if Ollama is running and the model is available.
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    analyzer = LLMAnalyzer(model=model)
    response = analyzer.query_ollama("Reply with 'OK' if you can read this.")
    
    if "Error" in response:
        return False, response
    else:
        return True, f"✅ Successfully connected to Ollama with model '{model}'"


if __name__ == "__main__":
    # Quick test
    success, message = test_ollama_connection()
    print(message)
    
    if success:
        analyzer = LLMAnalyzer()
        #test_output = "interface bond0\n  admin-status up\n  oper-status down\n  in-errors 0\n  out-errors 150"
        #result = analyzer.analyze_interface_output(test_output, "Bond interface is not coming up")
        #print("\nTest Analysis:")
        #print(result)
