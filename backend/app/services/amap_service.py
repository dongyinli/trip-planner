"""Amap MCP service wrapper"""

from typing import List, Dict, Any, Optional
from hello_agents.tools import MCPTool
from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo

# Global MCP tool instance
_amap_mcp_tool = None


def get_amap_mcp_tool() -> MCPTool:
    """
    Get the Amap MCP tool instance (singleton)
    
    Returns:
        MCPTool instance
    """
    global _amap_mcp_tool
    
    if _amap_mcp_tool is None:
        settings = get_settings()
        
        if not settings.amap_api_key:
            raise ValueError("Amap API Key is not configured. Please set AMAP_API_KEY in the .env file")
        
        # Create the MCP tool
        _amap_mcp_tool = MCPTool(
            name="amap",
            description="Amap map service, supporting POI search, route planning, weather queries and more",
            server_command=["uvx", "amap-mcp-server"],
            env={"AMAP_MAPS_API_KEY": settings.amap_api_key},
            auto_expand=True  # Automatically expand into individual tools
        )
        
        print(f"✅ Amap MCP tool initialized successfully")
        print(f"   Number of tools: {len(_amap_mcp_tool._available_tools)}")
        
        # Print the list of available tools
        if _amap_mcp_tool._available_tools:
            print("   Available tools:")
            for tool in _amap_mcp_tool._available_tools[:5]:  # Print only the first 5
                print(f"     - {tool.get('name', 'unknown')}")
            if len(_amap_mcp_tool._available_tools) > 5:
                print(f"     ... and {len(_amap_mcp_tool._available_tools) - 5} more tools")
    
    return _amap_mcp_tool


class AmapService:
    """Amap service wrapper class"""
    
    def __init__(self):
        """Initialize the service"""
        self.mcp_tool = get_amap_mcp_tool()
    
    def search_poi(self, keywords: str, city: str, citylimit: bool = True) -> List[POIInfo]:
        """
        Search POIs
        
        Args:
            keywords: Search keywords
            city: City
            citylimit: Whether to restrict results to the city
            
        Returns:
            List of POI information
        """
        try:
            # Call the MCP tool
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_text_search",
                "arguments": {
                    "keywords": keywords,
                    "city": city,
                    "citylimit": str(citylimit).lower()
                }
            })
            
            # Parse the result
            # Note: the MCP tool returns a string that needs to be parsed
            # Simplified here; the JSON should actually be parsed
            print(f"POI search results: {result[:200]}...")  # Print the first 200 characters
            
            # TODO: Parse the actual POI data
            return []
            
        except Exception as e:
            print(f"❌ POI search failed: {str(e)}")
            return []
    
    def get_weather(self, city: str) -> List[WeatherInfo]:
        """
        Query the weather
        
        Args:
            city: City name
            
        Returns:
            List of weather information
        """
        try:
            # Call the MCP tool
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_weather",
                "arguments": {
                    "city": city
                }
            })
            
            print(f"Weather query result: {result[:200]}...")
            
            # TODO: Parse the actual weather data
            return []
            
        except Exception as e:
            print(f"❌ Weather query failed: {str(e)}")
            return []
    
    def plan_route(
        self,
        origin_address: str,
        destination_address: str,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        route_type: str = "walking"
    ) -> Dict[str, Any]:
        """
        Plan a route
        
        Args:
            origin_address: Origin address
            destination_address: Destination address
            origin_city: Origin city
            destination_city: Destination city
            route_type: Route type (walking/driving/transit)
            
        Returns:
            Route information
        """
        try:
            # Select the tool based on the route type
            tool_map = {
                "walking": "maps_direction_walking_by_address",
                "driving": "maps_direction_driving_by_address",
                "transit": "maps_direction_transit_integrated_by_address"
            }
            
            tool_name = tool_map.get(route_type, "maps_direction_walking_by_address")
            
            # Build the arguments
            arguments = {
                "origin_address": origin_address,
                "destination_address": destination_address
            }
            
            # Public transit requires the city parameters
            if route_type == "transit":
                if origin_city:
                    arguments["origin_city"] = origin_city
                if destination_city:
                    arguments["destination_city"] = destination_city
            else:
                # Other route types can also take city parameters for better accuracy
                if origin_city:
                    arguments["origin_city"] = origin_city
                if destination_city:
                    arguments["destination_city"] = destination_city
            
            # Call the MCP tool
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": tool_name,
                "arguments": arguments
            })
            
            print(f"Route planning result: {result[:200]}...")
            
            # TODO: Parse the actual route data
            return {}
            
        except Exception as e:
            print(f"❌ Route planning failed: {str(e)}")
            return {}
    
    def geocode(self, address: str, city: Optional[str] = None) -> Optional[Location]:
        """
        Geocoding (address to coordinates)

        Args:
            address: Address
            city: City

        Returns:
            Longitude/latitude coordinates
        """
        try:
            arguments = {"address": address}
            if city:
                arguments["city"] = city

            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_geo",
                "arguments": arguments
            })

            print(f"Geocoding result: {result[:200]}...")

            # TODO: Parse the actual coordinate data
            return None

        except Exception as e:
            print(f"❌ Geocoding failed: {str(e)}")
            return None

    def get_poi_detail(self, poi_id: str) -> Dict[str, Any]:
        """
        Get POI details

        Args:
            poi_id: POI ID

        Returns:
            POI detail information
        """
        try:
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_search_detail",
                "arguments": {
                    "id": poi_id
                }
            })

            print(f"POI detail result: {result[:200]}...")

            # Parse the result and extract images
            import json
            import re

            # Try to extract JSON from the result
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return data

            return {"raw": result}

        except Exception as e:
            print(f"❌ Failed to get POI details: {str(e)}")
            return {}


# Create the global service instance
_amap_service = None


def get_amap_service() -> AmapService:
    """Get the Amap service instance (singleton)"""
    global _amap_service
    
    if _amap_service is None:
        _amap_service = AmapService()
    
    return _amap_service

