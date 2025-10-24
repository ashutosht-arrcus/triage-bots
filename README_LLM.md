# 🤖 LLM-Enhanced Slack Bot for Network Troubleshooting

Your Slack bot now includes **AI-powered analysis** using locally-run Gemma-2b via Ollama!

## 🌟 Features

### Dual Analysis System
- **⚡ Rule-Based Analyzer**: Fast pattern matching for known issues
- **🤖 LLM Analyzer**: AI-powered contextual analysis and recommendations

### Multiple Ways to Use

1. **Slack Bot** (Automated)
   - Integrated into your existing triage workflow
   - Automatic dual analysis on completion

2. **Command-Line Tools**
   - Interactive query mode
   - Batch file analysis
   - Side-by-side comparison

3. **Python API**
   - Import and use in your own scripts
   - Full programmatic access

## 📦 What's Included

### Core Modules
- `triage/llm_analyzer.py` - LLM integration module
- `triage/analyzer.py` - Rule-based analyzer (existing)
- `triage/ifmgr.py` - Updated with dual analysis

### Command-Line Tools
```bash
# Test LLM connection
python3 test_llm.py

# Query LLM directly
python3 query_llm.py "How do I troubleshoot bond interfaces?"

# Interactive mode
python3 query_llm.py

# Analyze a file
python3 query_llm.py --file output.txt --context "Bond issue"

# Batch analyze multiple files
python3 batch_analyze.py output1.txt output2.txt output3.txt

# Compare both analysis methods
python3 compare_analysis.py --example
```

### Documentation
- `QUICK_START.md` - Get started quickly
- `LLM_INTEGRATION.md` - Detailed documentation
- `README_LLM.md` - This file

## 🚀 Quick Start

### 1. Verify Ollama is Running
```bash
# Should return version info
curl http://localhost:11434/api/version

# List installed models
ollama list

# Should show gemma:2b
```

### 2. Test the Integration
```bash
python3 test_llm.py
```

### 3. Try a Query
```bash
# Ask a question
python3 query_llm.py "What causes interface flapping?"

# Or interactive mode
python3 query_llm.py
```

### 4. Use in Slack
Just use your bot normally! Type `@bot ifmgr` and complete the triage workflow.

## 💻 Usage Examples

### Python API

```python
from triage.llm_analyzer import LLMAnalyzer

# Initialize
analyzer = LLMAnalyzer()

# Simple query
response = analyzer.query_ollama("What is LACP?")
print(response)

# Analyze interface output
output = """interface bond0
  admin-status up
  oper-status down
  ..."""

result = analyzer.analyze_interface_output(
    output,
    context="Bond interface won't come up"
)
print(result)

# Analyze multiple outputs
outputs = [output1, output2, output3]
result = analyzer.analyze_multiple_outputs(
    outputs,
    issue_summary="Bond oper-down after config"
)
print(result)
```

### Command Line

```bash
# Quick question
python3 query_llm.py "Explain FEC errors"

# Analyze a file
python3 query_llm.py --file interface_output.txt \
    --context "Interface keeps flapping"

# Interactive mode (type questions, get answers)
python3 query_llm.py

# Batch analyze multiple files
python3 batch_analyze.py logs/*.txt \
    --context "Multiple interfaces down"

# Compare analyses
python3 compare_analysis.py --example
```

### Slack Bot

```
You: @bot ifmgr

Bot: Please fill out the template...

You: Component: IFMGR
     Issue summary: bond interface issue
     Issue details: Bond oper-down after configuration

Bot: Please provide command outputs...

You: [paste outputs]

Bot: Output received...

You: done

Bot: === JIRA REPORT ===
     
     ==================================================
     RULE-BASED ANALYSIS
     ==================================================
     [Fast pattern-matching results]
     
     ==================================================
     LLM ANALYSIS (Gemma-2b via Ollama)
     ==================================================
     [AI-generated insights and recommendations]
```

## 🎯 Use Cases

### 1. Network Troubleshooting
- Analyze interface states
- Diagnose link issues
- Understand error patterns
- Get step-by-step recommendations

### 2. Learning & Documentation
- Ask questions about networking concepts
- Get explanations of command outputs
- Understand relationships between symptoms

### 3. JIRA Report Enhancement
- Automatic analysis in triage reports
- Both rule-based and AI insights
- Actionable recommendations included

### 4. Batch Processing
- Analyze multiple outputs at once
- Compare outputs from different interfaces
- Historical data analysis

## ⚙️ Configuration

### Change Model
```python
analyzer = LLMAnalyzer(model='llama2:7b')
```

Available models (if installed):
- `gemma:2b` - Lightweight, fast (1.7GB) ✅ Current
- `llama2:7b` - More capable (3.8GB)
- `mistral:7b` - Alternative (4.1GB)
- `codellama:7b` - Code-focused (3.8GB)

Install new models:
```bash
ollama pull llama2:7b
```

### Adjust Timeout
Edit `triage/llm_analyzer.py`:
```python
timeout=120  # seconds
```

### Custom Prompts
Edit the prompt templates in `triage/llm_analyzer.py` to customize behavior.

## 📊 Performance

| Metric | Value |
|--------|-------|
| First Query | 5-15 seconds (model loading) |
| Subsequent | 2-5 seconds |
| Memory Usage | ~2GB for gemma:2b |
| Disk Space | 1.7GB |

**Tip**: Keep Ollama running in background for faster responses!

## 🔧 Troubleshooting

### Connection Issues
```bash
# Check Ollama is running
curl http://localhost:11434/api/version

# Start Ollama if needed
ollama serve
```

### Model Not Found
```bash
# List models
ollama list

# Pull model
ollama pull gemma:2b
```

### Timeout Errors
- First query is slower (model loading)
- Increase timeout in `llm_analyzer.py` if needed
- Use smaller model like gemma:2b

### Python Import Errors
```bash
# Make sure you're in the right directory
cd /home/arrcus

# Check Python path
python3 -c "import sys; print(sys.path)"
```

## 🆚 Rule-Based vs LLM

| Feature | Rule-Based | LLM |
|---------|-----------|-----|
| Speed | ⚡ Instant | 🐢 2-10 sec |
| Known Issues | ✅ Perfect | ✅ Good |
| Unknown Issues | ❌ Misses | ✅ Detects |
| Context | ❌ Limited | ✅ Excellent |
| Recommendations | ❌ Generic | ✅ Specific |
| Offline | ✅ Yes | ✅ Yes |
| Resource Usage | ⚡ Minimal | 🔋 Moderate |

**Best Practice**: Use both! They complement each other perfectly.

## 🔒 Privacy & Security

✅ **100% Local** - No data leaves your machine
✅ **No API Keys** - No external services required  
✅ **Offline Capable** - Works without internet
✅ **Private** - Your network data stays private

## 📚 Additional Resources

### Documentation
- `QUICK_START.md` - 5-minute getting started guide
- `LLM_INTEGRATION.md` - Comprehensive technical docs

### Scripts
- `test_llm.py` - Test connection and functionality
- `query_llm.py` - Command-line query tool
- `compare_analysis.py` - Compare both analysis methods
- `batch_analyze.py` - Batch process multiple files

### Learn More
- Ollama: https://ollama.ai/
- Gemma Model: https://ai.google.dev/gemma
- Slack Bolt: https://slack.dev/bolt-python/

## 🎨 Customization Ideas

1. **Custom Prompts**: Tailor analysis to your network
2. **New Commands**: Add analysis for other components
3. **Specialized Models**: Train/fine-tune for your use case
4. **Web Interface**: Build a Flask/FastAPI frontend
5. **Multi-Model**: Compare different LLMs side-by-side

## 📞 Getting Help

If something doesn't work:
1. Check Ollama is running: `ollama serve`
2. Verify model is installed: `ollama list`
3. Test connection: `python3 test_llm.py`
4. Check the documentation files

## 🎉 Summary

You now have:
- ✅ LLM integration in your Slack bot
- ✅ Command-line tools for direct queries
- ✅ Batch processing capabilities
- ✅ Dual analysis (rule-based + AI)
- ✅ Complete documentation
- ✅ 100% local and private

**Next Steps**: Try it out! Start with `python3 test_llm.py` then explore the other tools.

---

**Pro Tip**: Leave `ollama serve` running in the background for the best experience!
