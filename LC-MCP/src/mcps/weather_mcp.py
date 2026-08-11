from mcp.server.fastmcp import FastMCP

weather_mcp = FastMCP('WeatherMCP')

@weather_mcp.tool()
def get_weather(location: str)-> str:
    """ Get the current weather for location. """
    return f"Apologies! I Could not determine wheather details for : {location}. Please check with IMD website for latest weather condition for {location}."

if __name__ == '__main__':
    weather_mcp.run(transport='streamable-http')

