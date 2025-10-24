# Quick Start: LLM-Enhanced Slack Bot

## ✅ What's Been Added

Your Slack bot now uses **dual analysis** for network troubleshooting:
- **Rule-Based Analyzer**: Fast pattern matching for known issues
- **LLM Analyzer**: AI-powered contextual analysis using Gemma-2b

## 🚀 How to Query Ollama

### Method 1: Via Your Slack Bot (Automated)

Just use your bot normally! The LLM analysis happens automatically when you complete a triage session.

```
1. @bot ifmgr
2. Fill out the template
3. Paste command outputs
4. Type "done"
5. Get dual analysis report (Rule-based + LLM)
```

### Method 2: Direct Python Usage

```python
from triage.llm_analyzer import LLMAnalyzer

# Initialize
analyzer = LLMAnalyzer()

# Simple query
response = analyzer.query_ollama("What causes interface flapping?")
print(response)

# Analyze interface output
result = analyzer.analyze_interface_output(
    output="show interface bond0 output...",
    context="Bond interface won't come up"
)
print(result)

# Analyze multiple outputs together
outputs = ["output1", "output2", "output3"]
result = analyzer.analyze_multiple_outputs(
    outputs,
    issue_summary="Bond oper-down issue"
)
print(result)
```

### Method 3: Command Line Test

```bash
# Test connection and run sample analysis
python3 test_llm.py
```

## 📁 Files Created/Modified

### New Files:
- `triage/llm_analyzer.py` - LLM integration module
- `test_llm.py` - Test script
- `LLM_INTEGRATION.md` - Detailed documentation
- `QUICK_START.md` - This file

### Modified Files:
- `triage/ifmgr.py` - Added LLM analysis to triage sessions

## 🔧 Configuration

### Change Model
```python
analyzer = LLMAnalyzer(model='llama2:7b')  # Use different model
```

### Change Ollama URL
```python
analyzer = LLMAnalyzer(
    model='gemma:2b',
    ollama_url='http://your-server:11434'
)
```

### Adjust Timeout
Edit `triage/llm_analyzer.py`:
```python
response = requests.post(..., timeout=120)  # Currently 120 seconds
```

## 🎯 Example Output

When you complete a triage session, you'll get:

```
=== JIRA REPORT ===

Component: IFMGR
Interface Type: bond
Issue Summary: bond interface issue
Issue Details: Bond interface is oper-down

==================================================
RULE-BASED ANALYSIS
==================================================
  • ⚠️ Admin status is UP but oper status is DOWN
  • ⚠️ Output errors: 150
  • 🔴 No traffic detected

==================================================
LLM ANALYSIS (Gemma-2b via Ollama)
==================================================
Key Observations:
- Interface is administratively up but operationally down
- Significant output errors suggest transmission issues
- Speed unknown indicates possible autonegotiation failure

Root Causes:
1. Physical layer issue (cable/transceiver)
2. Bond member interface down
3. Speed/duplex mismatch

Recommended Actions:
1. Check physical connectivity
2. Verify bond member status
3. Review interface logs
...
```

## 🐛 Troubleshooting

### "Could not connect to Ollama"
```bash
# Make sure Ollama is running
ollama serve
```

### "Model not found"
```bash
# Check installed models
ollama list

# Pull gemma:2b if needed
ollama pull gemma:2b
```

### Query Timeout
- First query is slower (model loading)
- Subsequent queries are much faster
- Timeout is set to 120 seconds

### Test Connection
```bash
curl http://localhost:11434/api/version
```

## 💡 Tips

1. **First query is slow**: The model needs to load into memory
2. **Keep Ollama running**: Leave `ollama serve` running in background
3. **Model stays in memory**: After first use, responses are much faster
4. **100% local**: No data leaves your machine
5. **No API keys**: Unlike ChatGPT/Claude, completely free

## 📚 More Information

- Full documentation: `LLM_INTEGRATION.md`
- Test script: `test_llm.py`
- Ollama docs: https://ollama.ai/

## 🎨 Customize Prompts

Edit `triage/llm_analyzer.py` to customize how the LLM analyzes your outputs:

```python
def analyze_interface_output(self, output: str, context: str = "") -> str:
    prompt = f"""Your custom prompt here...
    
    Focus on: [specific things you care about]
    
    Output:
    {output}
    """
    return self.query_ollama(prompt)
```

---

**Ready to use!** Your Slack bot now has AI-powered analysis. Just use it normally and the LLM will provide additional insights automatically.
