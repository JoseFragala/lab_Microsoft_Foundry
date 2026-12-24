# Microsoft Foundry Lab

This Python lab started with a single question hardcoded in the script. The next version read a prompt from the terminal. The chat streams answers as they arrive, uses tools and remembers completed turns across restarts.

**Latest experiment** · [Tool calling for inventory, shipping and order totals](#tool-calling)

**Previous experiment** · [Reasoning effort, token usage and latency](#reasoning-effort-experiment)

## Learning path

The table tracks the experiments in order. This repository contains the current implementation. Earlier approaches such as `previous_response_id` are milestones in the learning path.

| Step | Experiment | Status |
| --- | --- | --- |
| 01 | Connect to Microsoft Foundry | Complete |
| 02 | Authenticate with Microsoft Entra ID | Complete |
| 03 | Run model inference with a fixed question | Complete |
| 04 | Read dynamic prompts with Python's `input()` | Complete |
| 05 | Continue a conversation with `previous_response_id` | Complete |
| 06 | Manage conversation context manually | Complete |
| 07 | Persist conversation history with SQLite | Complete |
| 08 | Stream responses | Complete |
| 09 | Monitor token usage and latency | Complete |
| 10 | Tool calling (function calling) | Complete |
| 11 | Structured outputs | Planned |
| 12 | Embeddings | Planned |
| 13 | Retrieval-augmented generation (RAG) | Planned |
| 14 | AI agents | Planned |

## Tool calling

The first step is a local Python function, `check_inventory(product_id)`. Run `python tools.py` to try three sample lookups without an Azure connection.

| Product ID | Expected result |
| --- | --- |
| 1001 | Upright Freezer, 15 units in stock |
| 1003 | Electric Fryer, zero units in stock |
| 9999 | Product not found |

`main.py` handles the conversation, `agent.py` runs the tool loop, and `tools.py` defines the available functions. `database.py` saves only completed question and answer pairs. `foundry.py` manages the Azure client.

`function_calling.py` is a standalone teaching example for one question. The chat does not import it.

After the [Azure setup](#run-the-chat), run `python main.py` with a deployment that supports tool calling and low reasoning effort. Try asking “How many units of products 1001 and 1003 are available?”

To try all three tools, ask “How much do two units of product 1001 cost with shipping to CEP 14805-429?” The sample shipping rate is R$49.90, bringing the total to R$6,049.70.

The script prints each tool call and sends the result back with its call ID. With `store=False`, it carries forward the model output, including encrypted reasoning, until the model answers or reaches ten requests. Unknown tools and invalid arguments return errors to the model so it can retry. The agent executes tools only after the stream completes. If a stream fails or ends early, the chat discards the interrupted turn.

## Run the chat

Use Python 3.10 or later, the Azure CLI and a Microsoft Foundry deployment that supports the Responses API. Your signed-in identity needs permission to run inference.

From the repository root in PowerShell, create an isolated environment and sign in.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
az login --output none
```

Enter your trusted Azure OpenAI v1 base URL and deployment name when prompted. These variables last for the current PowerShell session.

```powershell
$env:FOUNDRY_BASE_URL = Read-Host "Base URL (https://<resource>.openai.azure.com/openai/v1/)"
$env:FOUNDRY_DEPLOYMENT = Read-Host "Deployment name"
.\.venv\Scripts\python.exe main.py
```

The client also accepts `https://<resource>.services.ai.azure.com/openai/v1/`. It uses Microsoft Entra ID through `DefaultAzureCredential`. No API key is required.

## Try a conversation

1. Ask `How many units of product 1001 are available?`
2. Type `/exit` or `sair`, restart the program and ask `How much would two cost with shipping to 14805-429?` to check persistent context.
3. Type `/clear` or `limpar` to remove the local history and start a fresh conversation.

SQLite stores completed turns in plain text in `conversations.db` in the working directory. Each request sends the entire local history plus the new question to Azure with `store=False`. Avoid sensitive prompts. Longer conversations can increase input token usage and cost. Clearing the local database does not retract previous requests.

## Reasoning effort experiment

Each run used the same Portuguese prompt. Its English translation is “Explain the difference between Azure Functions and Azure App Service in up to 100 words.”

| Effort | Total latency (s) | Approx. TTFT (s) | Effective TPS |
| --- | ---: | ---: | ---: |
| Low | 7.067145 | 5.62 | 36.08 |
| Medium | 12.603616 | 11.39 | 70.69 |
| High | 24.091542 | 22.82 | 83.97 |

| Effort | Input | Cached input | Reasoning | Non-reasoning output | Total output | Total tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | 35 | 0 | 64 | 191 | 255 | 290 |
| Medium | 35 | 0 | 768 | 123 | 891 | 926 |
| High | 35 | 0 | 1,856 | 167 | 2,023 | 2,058 |

Low effort returned the first text fastest and used the fewest tokens. High effort took 3.41 times as long and used 7.10 times as many total tokens as low effort. These observations cover one run per setting. The experiment did not measure answer quality.

**How to read the metrics.** Timing starts just before the request. Approximate time to first token (TTFT) ends at the first nonempty text fragment. Total latency ends at the completion event. Effective tokens per second (TPS) divides all output tokens, including reasoning, by total latency in seconds. This explains why high effort had the highest TPS even though the user waited longest for text.

### Run your own comparison

Run the separate streaming experiment with a deployment that supports all three effort levels. Run one command at a time, enter the same prompt and type `/exit` before starting the next run. Use a fresh working directory with no existing chat history for each trial, or use `/clear` if you want to delete the current local history.

```powershell
.\.venv\Scripts\python.exe streaming.py --effort low
.\.venv\Scripts\python.exe streaming.py --effort medium
.\.venv\Scripts\python.exe streaming.py --effort high
```

Omit `--effort` to use the deployment default. Repeat each setting several times and compare medians to reduce the impact of timing variation.

## Offline tests

Run `python -m unittest -v` to check tool calls, recovery after failed turns, streaming, metrics, reasoning settings, interrupted responses and history clearing using a simulated client and an in-memory database. No Azure connection is needed.
