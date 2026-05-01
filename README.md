# Seattle Hotel Agent - Microsoft Agent Framework Sample

This project demonstrates how to build a **custom AI agent in Python** using the [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview).

## What This Project Does

✅ **Creates a custom agent** - Uses Microsoft Agent Framework to build a Seattle Hotel Agent  
✅ **Runs locally** - Start the agent as an HTTP server on your machine (`http://localhost:8088`)  
✅ **Executes Python tools** - The agent can call Python functions (like `get_available_hotels`)  
✅ **Dockerized** - Package the agent in a container with a Dockerfile  
✅ **Deployed to Cloud** - Push the container to Azure Container Registry and host it in Microsoft Foundry  

## Quick Overview

**Agent Purpose:** Find available hotels in Seattle based on dates and budget.

**Key Files:**
- `main.py` - The agent code using Microsoft Agent Framework
- `Dockerfile` - Container definition for cloud deployment
- `requirements.txt` - Python dependencies
- `.env` - Configuration (endpoint and model name)

## Why Hosted Agents

This section is based on the official Microsoft Learn guidance for hosted agents:
[What are hosted agents?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents?view=foundry)

### What was difficult before hosted agents

When building agentic apps with open-source frameworks, teams typically had to manage many platform concerns themselves:

- Containerization and web server setup
- Security and identity configuration
- Session/memory persistence behavior
- Scaling and runtime lifecycle
- Observability, versioning, and rollback operations

This created extra operational complexity beyond just writing the agent logic.

### What is a hosted agent

In Microsoft Foundry, a hosted agent is a **containerized agent application** that you build and deploy as your own code.

- You package your agent as a container image and push it to Azure Container Registry.
- Foundry Agent Service pulls the image, provisions compute, creates a dedicated Microsoft Entra agent identity, and exposes a dedicated endpoint.
- Your code handles requests and can call Foundry models, tools, and downstream Azure services.

### Advantages of hosted agents

- Bring your own code/framework (Microsoft Agent Framework, LangGraph, Semantic Kernel, or custom code)
- Support for multiple protocols, including OpenAI-compatible `Responses` and custom `Invocations`
- Managed scaling and lifecycle (including idle deprovisioning and resume behavior)
- Session isolation with persistent state (`$HOME` and `/files`)
- Built-in agent identity and endpoint creation per deployment
- Immutable versioning model for safer updates and rollout patterns

In this sample, you create the custom Python agent locally, dockerize it, push it to Azure Container Registry, and deploy it as a hosted agent in Microsoft Foundry.

## Prerequisites

1. **Python 3.10+** - Check version: `python --version`
2. **Microsoft Foundry Project** - Create one in Azure with a deployed chat model
3. **Azure CLI** - For authentication: Run `az login`

## Setup (5 minutes)

### Step 1: Set Environment Variables

Create a `.env` file in this folder with your Microsoft Foundry details:

```
PROJECT_ENDPOINT=https://<your-resource>.services.ai.azure.com/api/projects/<your-project>
MODEL_DEPLOYMENT_NAME=gpt-4.1-mini
```

Or set them in PowerShell:

```powershell
$env:PROJECT_ENDPOINT="https://<your-resource>.services.ai.azure.com/api/projects/<your-project>"
$env:MODEL_DEPLOYMENT_NAME="gpt-4.1-mini"
```

### Step 2: Create Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Running Locally

### Option 1: Press F5 (Easiest)

Press **F5** in VS Code to start the agent with debugging enabled.

### Option 2: Run in Terminal

```bash
python main.py
```

The agent will start on `http://localhost:8088/`

### Test the Agent

Open your browser and go to `http://localhost:8088/` - you'll see a simple form to test the agent.

Or use PowerShell:

```powershell
$body = @{
    input = "Find hotels in Seattle from 2025-03-15 to 2025-03-18 under $200"
    stream = $false
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8088/responses -Method Post -Body $body -ContentType "application/json"
```

## Deploying to Cloud

### How It Works

Your local agent code is:
1. **Containerized** using the Dockerfile
2. **Pushed** to Azure Container Registry
3. **Deployed** to Microsoft Foundry

### Deploy Steps

1. In VS Code, open the Command Palette (`Ctrl+Shift+P`)
2. Run: `Microsoft Foundry: Deploy Hosted Agent`
3. Follow the prompts - the extension will handle everything:
   - Create/use Azure Container Registry
   - Build the Docker image
   - Push it to the registry
   - Start the agent in Microsoft Foundry

Once deployed, test it using the Foundry agent playground in the extension.

## Project Structure

**main.py** - Agent code using Microsoft Agent Framework
- Creates the agent with custom tools
- Runs as HTTP server
- Tool: `get_available_hotels()` - searches available hotels

**Dockerfile** - Container setup
- Packages Python app
- Ready for Azure Container Registry

**requirements.txt** - Dependencies
- `azure-ai-agentserver-agentframework` - Microsoft Agent Framework
- `azure-identity` - Azure authentication
- `python-dotenv` - Load .env file

## Learn More

- [Microsoft Agent Framework Documentation](https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview)
- [Deploy Hosted Agents to Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents?view=foundry)
- [Azure Container Registry](https://learn.microsoft.com/en-us/azure/container-registry/)
