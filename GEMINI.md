# GEMINI Context: RMV MCP Server

This project is a Model Context Protocol (MCP) server that provides access to RMV (Rhein-Main-Verkehrsverbund) public transport data.

## Project Overview

- **Purpose**: Expose RMV API functionality (nearby stations, departure boards) as tools for AI agents using the MCP protocol.
- **Main Technologies**: 
    - **Language**: Python >= 3.13
    - **Framework**: `fastmcp` for MCP implementation.
    - **Package Management**: `uv` (Fast Python package installer).
    - **API Communication**: `requests` for calling RMV HAFAS APIs.
- **Architecture**: A standalone server running with `streamable-http` transport, allowing it to be used locally or deployed (e.g., to Cloud Run).

## Building and Running

### Prerequisites
- [uv](https://github.com/astral-sh/uv) installed.
- RMV API `ACCESS_ID`. Obtain one from the [RMV open data platform](https://www.rmv.de/c/de/fahrplan/api-service/api-key-bestellen).

### Setup
1. Create a `.env` file in the root directory:
   ```env
   ACCESS_ID="your-rmv-api-access-id"
   PORT=8080
   ```
2. Install dependencies:
   ```bash
   uv sync
   ```

### Running the Server
- **Locally**:
  ```bash
  uv run rmv_server.py
  ```
- **With Docker**:
  ```bash
  docker build -t rmv-mcp .
  docker run -p 8080:8080 --env-file .env rmv-mcp
  ```

### Testing
- Use the included test client:
  ```bash
  uv run rmv_client.py
  ```

## Available Tools (MCP)

- `get_nearbystations(lat: float, long: float)`: Returns a list of nearby public transport stations for given coordinates.
- `get_departureboard(id: str)`: Returns real-time departures (Bus, Train, Tram) for a specific station ID.

## Development Conventions

- **Tool Definition**: Tools are defined in `rmv_server.py` using the `@mcp.tool` decorator.
- **Error Handling**: Tools should gracefully handle API errors and return descriptive strings or JSON objects.
- **Environment Variables**: Use `.env` for secrets. `load_dotenv()` is used to load these at runtime.
- **Transport**: The server defaults to `streamable-http` on `0.0.0.0:$PORT`.
