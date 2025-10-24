# LLM Integration with Ollama

This document explains how to use the locally-run Gemma-2b model with your Slack bot for enhanced network troubleshooting analysis.

## Setup

### 1. Install and Run Ollama

If you haven't already, make sure Ollama is running:

```bash
# Start Ollama server
ollama serve
```

### 2. Verify Gemma-2b Model

Check that the gemma:2b model is installed:

```bash
ollama list
```

If it's not installed, pull it:

```bash
ollama pull gemma:2b
```

### 3. Test the Connection

Run the test script to verify everything works:

```bash
python test_llm.py
```

## How It Works

### Architecture

Your Slack bot now uses **two analyzers in parallel**:

1. **Rule-Based Analyzer** (`triage/analyzer.py`)
   - Pattern matching and regex-based analysis
   - Fast and deterministic
   - Checks for specific known issues (errors, link state, FEC errors, etc.)

2. **LLM Analyzer** (`triage/llm_analyzer.py`)
   - Uses Gemma-2b via Ollama
   - Provides contextual insights and recommendations
   - Understands the relationship between multiple command outputs

### Querying Ollama

The `LLMAnalyzer` class provides several methods to query your local LLM:

#### Basic Query
```python
from triage.llm_analyzer import LLMAnalyzer

analyzer = LLMAnalyzer()
response = analyzer.query_ollama("Your question here")
print(response)
```

#### Analyze Single Output
```python
analyzer = LLMAnalyzer()
result = analyzer.analyze_interface_output(
    output="show interface bond0 output...",
    context="Bond interface is not coming up"
)
```

#### Analyze Multiple Outputs
```python
analyzer = LLMAnalyzer()
outputs = [
    "show interface output...",
    "show lacp output...",
    "ip link show output..."
]
result = analyzer.analyze_multiple_outputs(
    outputs,
    issue_summary="Bond interface is oper-down"
)
```

### Using Different Models

You can use any model installed in Ollama:

```python
# Use a different model
analyzer = LLMAnalyzer(model='llama2:7b')

# Use a different Ollama URL (if not running locally)
analyzer = LLMAnalyzer(
    model='gemma:2b',
    ollama_url='http://remote-server:11434'
)
```

## Slack Bot Integration

The bot automatically uses both analyzers when processing triage sessions:

1. **User starts triage**: Mentions "ifmgr" in Slack
2. **Bot collects outputs**: User pastes command outputs
3. **User finishes**: Types "done"
4. **Dual Analysis**: 
   - Rule-based analyzer checks for known patterns
   - LLM analyzes outputs in context
5. **Combined Report**: JIRA report includes both analyses

### Example Flow

```
User: @bot ifmgr

Bot: Please fill out the following template:
     Component: IFMGR
     Issue summary: [bond/swp/vlan/breakout] interface issue
     ...

User: Component: IFMGR
      Issue summary: bond interface issue
      Issue details: Bond interface is oper-down after configuration

Bot: === BOND Interface Triage ===
     Please provide the following command outputs:
     1. show interface bond0
     2. show lacp bond0
     ...

User: [pastes command outputs]

Bot: Output received. Type 'done' when finished...

User: done

Bot: === JIRA REPORT ===
     
     ==================================================
     RULE-BASED ANALYSIS
     ==================================================
     [Pattern-based findings]
     
     ==================================================
     LLM ANALYSIS (Gemma-2b via Ollama)
     ==================================================
     [AI-generated insights and recommendations]
```

## API Reference

### LLMAnalyzer Class

#### Constructor
```python
LLMAnalyzer(model='gemma:2b', ollama_url='http://localhost:11434')
```

#### Methods

- `query_ollama(prompt, stream=False)` - Send raw prompt to LLM
- `analyze_interface_output(output, context="")` - Analyze single output
- `analyze_multiple_outputs(outputs, issue_summary="")` - Analyze multiple outputs
- `generate_summary(rule_based_findings, llm_analysis)` - Combine both analyses

### Utility Functions

```python
from triage.llm_analyzer import test_ollama_connection

# Test if Ollama is accessible
success, message = test_ollama_connection()
if success:
    print("✅ Ollama is running!")
```

## Troubleshooting

### Connection Errors

If you see "Could not connect to Ollama":

1. Make sure Ollama is running: `ollama serve`
2. Check if the port is correct (default: 11434)
3. Try: `curl http://localhost:11434/api/version`

### Timeout Errors

If queries timeout:

1. The model might be loading (first query is slower)
2. Increase timeout in `llm_analyzer.py` if needed
3. Use a smaller model like `gemma:2b` instead of larger models

### Model Not Found

If you see "model not found":

1. Check installed models: `ollama list`
2. Pull the model: `ollama pull gemma:2b`
3. Verify the model name in your code

## Performance Notes

- **First query**: Slower (model loading)
- **Subsequent queries**: Faster (model cached in memory)
- **Model size**: Gemma-2b is lightweight (~1.4GB)
- **Timeout**: Default 30 seconds per query

## Advanced Usage

### Custom Prompts

You can customize the prompts in `llm_analyzer.py` to fit your needs:

```python
def analyze_interface_output(self, output: str, context: str = "") -> str:
    prompt = f"""Your custom prompt here...
    
    Command Output:
    {output}
    
    Provide analysis...
    """
    return self.query_ollama(prompt)
```

### Streaming Responses

For real-time streaming (useful for long responses):

```python
analyzer = LLMAnalyzer()
response = analyzer.query_ollama("Your prompt", stream=True)
```

## Benefits of Dual Analysis

1. **Speed**: Rule-based analysis is instant
2. **Accuracy**: LLM provides contextual understanding
3. **Reliability**: Rule-based catches known issues even if LLM fails
4. **Insights**: LLM can identify subtle patterns and relationships
5. **Offline**: No external API keys or internet required!

## Next Steps

- Experiment with different models (llama2, mistral, etc.)
- Customize prompts for your specific use cases
- Add more analysis methods to `LLMAnalyzer`
- Create specialized analyzers for different components

---

**Note**: The LLM runs completely locally on your machine. No data is sent to external servers!
