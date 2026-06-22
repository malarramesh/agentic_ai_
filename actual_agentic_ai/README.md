# Actual Multi-Agent LLM AI for Intelligent Bot Tasks

This standalone project performs the same operational workflow as the Intelligent Bot, but as a multi-agent AI system.

The required flow is:

```text
User goal
  -> LLM Supervisor Agent
  -> Dependency Agent: validate server and install pre-dependencies
  -> Dependency Agent: revalidate before deployment
  -> Repository Agent: clone or update Phase 2 repo
  -> Model Agent: prepare model assets
  -> Container Agent: deploy Docker services
  -> Health Agent: verify services
  -> Final report and memory
```

If no LLM key is configured, the same workflow still runs through the deterministic fallback planner.

## Agents

- `supervisor_agent`: turns the goal into an ordered plan and delegates to specialists
- `dependency_agent`: validates CPU, RAM, storage, Python, Docker, GPU, CUDA, and ffmpeg; installs missing scriptable dependencies
- `repository_agent`: clones or pulls the deployment repository
- `model_agent`: prepares model assets before containers start
- `container_agent`: deploys, restarts, and inspects Docker containers
- `health_agent`: checks API, dashboard, and Triton health endpoints

## Quick Start

```bash
pip install -r requirements.txt
python main.py "install pre dependencies and run phase 2 deployment"
```

Dry-run is the default. It only plans and shows agent ownership.

To execute real actions:

```bash
python main.py "install pre dependencies and run phase 2 deployment" --execute
```

To force deterministic planning even with an LLM key:

```bash
python main.py "install pre dependencies and run phase 2 deployment" --no-llm
```

## LLM Setup

Copy `.env.example` to `.env` and set:

```bash
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Do not put secrets in chat. Keep API keys in `.env` or your machine's secret manager.

## Deployment Configuration

Set these in `.env`:

```bash
GIT_REPO_URL=http://your-git-server/team/New-Deployment-Architecture.git
GIT_BRANCH=main
TARGET_DIR=/home/azureuser/New-Deployment-Architecture
SERVER_USER=azureuser
API_BASE_URL=http://localhost:3300
DASHBOARD_URL=http://localhost:80
TRITON_URL=http://localhost:18000/v2/health/ready
```

## Examples

```bash
python main.py "check server status"
python main.py "install missing dependencies"
python main.py "prepare server and deploy full stack"
python main.py "restart services and verify health"
python main.py "install pre dependencies and then run phase 2" --execute
```

## Safety

- Dry-run is default.
- Real installs/deployments require `--execute`.
- Phase 2 is gated behind validation, dependency installation, and revalidation.
- If pre-dependency revalidation fails during execution, Phase 2 is stopped.
