import requests
from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_city_weather(city: str):
    """ Returns the weather of the city """
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=5)
    response.raise_for_status() # this raises an HTTPError for bad responses (4xx or 5xx)
    return response.text

mcp.run(show_banner=False) 