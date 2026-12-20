# Microsoft Foundry Lab

This Python lab started with a single question hardcoded in the script. The next version read a prompt from the terminal. Today the chat streams text as it arrives and remembers earlier turns across restarts.

**Current experiment** · Streaming responses  
**Next experiment** · Token usage and latency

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
| 08 | Stream responses | In testing |
| 09 | Monitor token usage and latency | Next |
| 10 | Function calling | Planned |
| 11 | Structured outputs | Planned |
| 12 | Embeddings | Planned |
| 13 | Retrieval-augmented generation (RAG) | Planned |
| 14 | AI agents | Planned |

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

1. Ask `What is an Azure resource group?` and watch the answer appear in fragments.
2. Type `/exit`, restart the program and ask `Can you give me an example of that?` to check persistent context.
3. Type `/clear` to remove the local history and start a fresh conversation.

SQLite stores completed turns in plain text in `conversations.db` in the working directory. Each request sends the entire local history plus the new question to Azure with `store=False`. Avoid sensitive prompts. Longer conversations can increase input token usage and cost. Clearing the local database does not retract previous requests.

## Next experiment

Compare the same question in a fresh chat and after several turns. Record input, output and total token counts from the completed response. Measure time to the first nonempty text fragment and total elapsed time separately. Keep the deployment fixed and repeat each run to compare medians. Record only aggregate measurements, without prompt text or credentials.

## Offline tests

Run `python -m unittest -v` to check streaming, interrupted responses and history clearing using a simulated client and an in-memory database. No Azure connection is needed.
