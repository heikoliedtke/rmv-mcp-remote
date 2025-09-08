#create a simple mcp server using fastmcp. create a dummyfunction called destinationbard
from fastmcp import FastMCP
import os
import asyncio
import requests
import json
from dotenv import load_dotenv
BASE_URL = "https://www.rmv.de/hapi"
import logging

#load an environment variable from .env


load_dotenv() 
ACCESS_ID = os.getenv("ACCESS_ID")
mcp = FastMCP(name="RMV MCP")
logger = logging.getLogger(__name__)        


@mcp.tool
def get_nearbystations(lat:float, long:float):
    """
    Use this to get the list of nearby public transport stations of a given coordinate in latitude and longitude.

    """
    if ACCESS_ID == "YOUR_ACCESS_ID":
        return "Please replace 'YOUR_ACCESS_ID' with your actual RMV API accessId."

    endpoint = f"{BASE_URL}/location.nearbystops"
    params = {
        "accessId": ACCESS_ID,
        "originCoordLong":long,
        "originCoordLat":lat,
        "format": "json",
        "type": "S",
        "maxNo": 5,
    }
    try:
        response = requests.get(endpoint, params)
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.JSONDecodeError:
        return f"Error: Failed to decode JSON. Response text was: {response.text}"
    except requests.exceptions.RequestException as e:
        return f"An error occurred: {e}"





@mcp.tool
def get_departureboard(id:str):
    """
    Use this to get all public transport departures for a given station. Public transport can be either Bus, Train, Tram.
    You need to know the id of the station!
    """
    #id="A=1@O=Trebur Tannenweg@X=8412105@Y=49929442@U=80@L=3014302@"
    if ACCESS_ID == "YOUR_ACCESS_ID":
        return "Please replace 'YOUR_ACCESS_ID' with your actual RMV API accessId."
    endpoint = f"{BASE_URL}/departureBoard"
    params = {
        "accessId": ACCESS_ID,
        "id":id,
        "duration": "60",
        "type": "DEP",
        "format": "json",
    }
    try:
        response = requests.get(endpoint, params)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        # Pretty-printing the JSON response can be helpful for debugging
        # print(json.dumps(data, indent=2)) # This can be noisy, let's comment it out.
        return data
    except requests.exceptions.JSONDecodeError:
        return f"Error: Failed to decode JSON. Response text was: {response.text}"
    except requests.exceptions.RequestException as e:
        return f"An error occurred: {e}"


if __name__ == "__main__":
     logger.info(f"🚀 MCP server started on port {os.getenv('PORT', 8080)}")
     # Could also use 'sse' transport, host="0.0.0.0" required for Cloud Run.
     asyncio.run(
        mcp.run_async(
            transport="streamable-http",
            host="0.0.0.0",
            port=os.getenv("PORT", 8080),
        )
    )
