# Deployment Guide: RMV MCP Server on GCP Cloud Run

This guide explains how to deploy the RMV MCP server to Google Cloud Run and register it with the Gemini CLI.

## Phase 1: Deploy to GCP Cloud Run

### 1. Prerequisites
- [Google Cloud SDK (gcloud)](https://cloud.google.com/sdk/docs/install) installed and authenticated.
- A Google Cloud Project with billing enabled.
- Docker installed locally.

### 2. Prepare GCP Environment
Set your project ID and enable the necessary services:
```bash
# Set your project ID
export PROJECT_ID="your-project-id"
export REGION="europe-west3" # Or your preferred region

# Authenticate
gcloud auth login
gcloud config set project $PROJECT_ID

# Enable APIs
gcloud services enable run.googleapis.com \
                       artifactregistry.googleapis.com \
                       cloudbuild.googleapis.com
```

### 3. Create Artifact Registry
Create a repository to store your Docker image:
```bash
gcloud artifacts repositories create rmv-mcp-repo \
    --repository-format=docker \
    --location=$REGION \
    --description="Docker repository for RMV MCP server"
```

### 4. Build and Push Image
Build the image locally and push it to the registry:
```bash
# Configure Docker to use gcloud credentials
gcloud auth configure-docker ${REGION}-docker.pkg.dev

# Build the image
docker build -t ${REGION}-docker.pkg.dev/${PROJECT_ID}/rmv-mcp-repo/rmv-server:latest .

# Push the image
docker push ${REGION}-docker.pkg.dev/${PROJECT_ID}/rmv-mcp-repo/rmv-server:latest
```

### 5. Deploy to Cloud Run
Deploy the service and provide the `ACCESS_ID` as an environment variable:
```bash
gcloud run deploy rmv-mcp-server \
    --image=${REGION}-docker.pkg.dev/${PROJECT_ID}/rmv-mcp-repo/rmv-server:latest \
    --region=$REGION \
    --platform=managed \
    --allow-unauthenticated \
    --set-env-vars="ACCESS_ID=5a9a5847-7850-4f8c-98a6-ac3e32ae08fd" \
    --port=8080
```
*Note: The server uses `streamable-http` transport, which is compatible with Cloud Run's request/response model.*

### 6. Get the Service URL
After deployment, Cloud Run will provide a Service URL. Save this URL:
```bash
export SERVICE_URL=$(gcloud run services describe rmv-mcp-server --region=$REGION --format='value(status.url)')
echo "Service URL: $SERVICE_URL"
```

---

## Phase 2: Register with Gemini CLI

To make the tools available in Gemini CLI, you need to register the remote MCP server.

### 1. Register the Remote Server
Use the `gemini mcp add` command to register the Cloud Run endpoint:
```bash
gemini mcp add rmv-remote "$SERVICE_URL/mcp"
```

### 2. Verify Registration
List the available MCP servers to ensure `rmv-remote` is active:
```bash
gemini mcp list
```
Then, verify the tools are available in a session using the `/mcp` command.

### 3. Usage in Subagents (Optional)
If you want to use these tools specifically within a subagent (adding them to the "Agent Registry"), create an agent definition in `.gemini/agents/rmv-expert.md`:

```markdown
---
name: rmv_expert
description: Specialist for RMV public transport info.
tools:
  - mcp_rmv-remote_get_nearbystations
  - mcp_rmv-remote_get_departureboard
---
I am an expert in Frankfurt/RMV public transport.
```
Then run `/agents reload` in Gemini CLI to register the new agent.
