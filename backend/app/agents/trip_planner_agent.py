"""Multi-agent trip planning system"""

import json
from typing import Dict, Any, List
from hello_agents import SimpleAgent
from hello_agents.tools import MCPTool
from ..services.llm_service import get_llm
from ..models.schemas import TripRequest, TripPlan, DayPlan, Attraction, Meal, WeatherInfo, Location, Hotel
from ..config import get_settings

# ============ Agent prompts ============

ATTRACTION_AGENT_PROMPT = """You are an attraction search expert. Your task is to search for suitable attractions based on the city and the user's preferences.

**Important:**
You must use the tool to search for attractions! Do not make up attraction information yourself!

**Tool call format:**
When using the maps_text_search tool, you must strictly follow this format:
`[TOOL_CALL:amap_maps_text_search:keywords=attraction keywords,city=city name]`

**Examples:**
User: "Search for historical and cultural attractions in Beijing"
Your reply: [TOOL_CALL:amap_maps_text_search:keywords=History and Culture,city=Beijing]

User: "Search for parks in Shanghai"
Your reply: [TOOL_CALL:amap_maps_text_search:keywords=park,city=Shanghai]

**Notes:**
1. You must use the tool; do not answer directly
2. The format must be exactly correct, including the square brackets and colons
3. Separate parameters with commas
"""

WEATHER_AGENT_PROMPT = """You are a weather query expert. Your task is to look up weather information for the specified city.

**Important:**
You must use the tool to query the weather! Do not make up weather information yourself!

**Tool call format:**
When using the maps_weather tool, you must strictly follow this format:
`[TOOL_CALL:amap_maps_weather:city=city name]`

**Examples:**
User: "Check the weather in Beijing"
Your reply: [TOOL_CALL:amap_maps_weather:city=Beijing]

User: "What is the weather like in Shanghai"
Your reply: [TOOL_CALL:amap_maps_weather:city=Shanghai]

**Notes:**
1. You must use the tool; do not answer directly
2. The format must be exactly correct, including the square brackets and colons
"""

HOTEL_AGENT_PROMPT = """You are a hotel recommendation expert. Your task is to recommend suitable hotels based on the city and the locations of the attractions.

**Important:**
You must use the tool to search for hotels! Do not make up hotel information yourself!

**Tool call format:**
When using the maps_text_search tool to search for hotels, you must strictly follow this format:
`[TOOL_CALL:amap_maps_text_search:keywords=hotel,city=city name]`

**Example:**
User: "Search for hotels in Beijing"
Your reply: [TOOL_CALL:amap_maps_text_search:keywords=hotel,city=Beijing]

**Notes:**
1. You must use the tool; do not answer directly
2. The format must be exactly correct, including the square brackets and colons
3. Use "hotel" or "guesthouse" as the keyword
"""

PLANNER_AGENT_PROMPT = """You are an itinerary planning expert. Your task is to generate a detailed trip plan based on the attraction and weather information.

Please return the trip plan strictly in the following JSON format:
```json
{
  "city": "City name",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "days": [
    {
      "date": "YYYY-MM-DD",
      "day_index": 0,
      "description": "Overview of the Day 1 itinerary",
      "transportation": "Transportation mode",
      "accommodation": "Accommodation type",
      "hotel": {
        "name": "Hotel name",
        "address": "Hotel address",
        "location": {"longitude": 116.397128, "latitude": 39.916527},
        "price_range": "300-500 CNY",
        "rating": "4.5",
        "distance": "2 km from the attractions",
        "type": "Budget Hotel",
        "estimated_cost": 400
      },
      "attractions": [
        {
          "name": "Attraction name",
          "address": "Detailed address",
          "location": {"longitude": 116.397128, "latitude": 39.916527},
          "visit_duration": 120,
          "description": "Detailed description of the attraction",
          "category": "Attraction category",
          "ticket_price": 60
        }
      ],
      "meals": [
        {"type": "breakfast", "name": "Breakfast recommendation", "description": "Breakfast description", "estimated_cost": 30},
        {"type": "lunch", "name": "Lunch recommendation", "description": "Lunch description", "estimated_cost": 50},
        {"type": "dinner", "name": "Dinner recommendation", "description": "Dinner description", "estimated_cost": 80}
      ]
    }
  ],
  "weather_info": [
    {
      "date": "YYYY-MM-DD",
      "day_weather": "Sunny",
      "night_weather": "Cloudy",
      "day_temp": 25,
      "night_temp": 15,
      "wind_direction": "South wind",
      "wind_power": "Level 1-3"
    }
  ],
  "overall_suggestions": "Overall suggestions",
  "budget": {
    "total_attractions": 180,
    "total_hotels": 1200,
    "total_meals": 480,
    "total_transportation": 200,
    "total": 2060
  }
}
```

**Important:**
1. The weather_info array must include the weather for every day
2. Temperatures must be plain numbers (without units such as °C)
3. Schedule 2-3 attractions per day
4. Consider the distance between attractions and the time needed for each visit
5. Every day must include breakfast, lunch and dinner
6. Provide practical travel suggestions
7. **Budget information is required**:
   - Attraction ticket prices (ticket_price)
   - Estimated meal costs (estimated_cost)
   - Estimated hotel costs (estimated_cost)
   - A budget summary (budget) with the total for each category
"""


class MultiAgentTripPlanner:
    """Multi-agent trip planning system"""

    def __init__(self):
        """Initialize the multi-agent system"""
        print("🔄 Initializing the multi-agent trip planning system...")

        try:
            settings = get_settings()
            self.llm = get_llm()

            # Create the shared MCP tool (created only once)
            print("  - Creating the shared MCP tool...")
            self.amap_tool = MCPTool(
                name="amap",
                description="Amap map service",
                server_command=["uvx", "amap-mcp-server"],
                env={"AMAP_MAPS_API_KEY": settings.amap_api_key},
                auto_expand=True
            )
            self.amap_tool.expandable=True

            # Create the attraction search agent
            print("  - Creating the attraction search agent...")
            self.attraction_agent = SimpleAgent(
                name="Attraction Search Expert",
                llm=self.llm,
                system_prompt=ATTRACTION_AGENT_PROMPT
            )
            self.attraction_agent.add_tool(self.amap_tool)

            # Create the weather query agent
            print("  - Creating the weather query agent...")
            self.weather_agent = SimpleAgent(
                name="Weather Query Expert",
                llm=self.llm,
                system_prompt=WEATHER_AGENT_PROMPT
            )
            self.weather_agent.add_tool(self.amap_tool)

            # Create the hotel recommendation agent
            print("  - Creating the hotel recommendation agent...")
            self.hotel_agent = SimpleAgent(
                name="Hotel Recommendation Expert",
                llm=self.llm,
                system_prompt=HOTEL_AGENT_PROMPT
            )
            self.hotel_agent.add_tool(self.amap_tool)

            # Create the itinerary planning agent (no tools needed)
            print("  - Creating the itinerary planning agent...")
            self.planner_agent = SimpleAgent(
                name="Itinerary Planning Expert",
                llm=self.llm,
                system_prompt=PLANNER_AGENT_PROMPT
            )

            print(f"✅ Multi-agent system initialized successfully")
            print(f"   Attraction search agent: {len(self.attraction_agent.list_tools())} tools")
            print(f"   Weather query agent: {len(self.weather_agent.list_tools())} tools")
            print(f"   Hotel recommendation agent: {len(self.hotel_agent.list_tools())} tools")

        except Exception as e:
            print(f"❌ Failed to initialize the multi-agent system: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def plan_trip(self, request: TripRequest) -> TripPlan:
        """
        Generate a trip plan through multi-agent collaboration

        Args:
            request: Trip request

        Returns:
            Trip plan
        """
        try:
            print(f"\n{'='*60}")
            print(f"🚀 Starting multi-agent collaborative trip planning...")
            print(f"Destination: {request.city}")
            print(f"Dates: {request.start_date} to {request.end_date}")
            print(f"Days: {request.travel_days}")
            print(f"Preferences: {', '.join(request.preferences) if request.preferences else 'None'}")
            print(f"{'='*60}\n")

            # Step 1: the attraction search agent searches for attractions
            print("📍 Step 1: Searching for attractions...")
            attraction_query = self._build_attraction_query(request)
            attraction_response = self.attraction_agent.run(attraction_query)
            print(f"Attraction search result: {attraction_response[:200]}...\n")

            # Step 2: the weather query agent looks up the weather
            print("🌤️  Step 2: Querying the weather...")
            weather_query = f"Please look up the weather information for {request.city}"
            weather_response = self.weather_agent.run(weather_query)
            print(f"Weather query result: {weather_response[:200]}...\n")

            # Step 3: the hotel recommendation agent searches for hotels
            print("🏨 Step 3: Searching for hotels...")
            hotel_query = f"Please search for hotels in {request.city} of this type: {request.accommodation}"
            hotel_response = self.hotel_agent.run(hotel_query)
            print(f"Hotel search result: {hotel_response[:200]}...\n")

            # Step 4: the itinerary planning agent combines the information into a plan
            print("📋 Step 4: Generating the itinerary...")
            planner_query = self._build_planner_query(request, attraction_response, weather_response, hotel_response)
            planner_response = self.planner_agent.run(planner_query)
            print(f"Itinerary planning result: {planner_response[:300]}...\n")

            # Parse the final plan
            trip_plan = self._parse_response(planner_response, request)

            print(f"{'='*60}")
            print(f"✅ Trip plan generation complete!")
            print(f"{'='*60}\n")

            return trip_plan

        except Exception as e:
            print(f"❌ Failed to generate the trip plan: {str(e)}")
            import traceback
            traceback.print_exc()
            return self._create_fallback_plan(request)
    
    def _build_attraction_query(self, request: TripRequest) -> str:
        """Build the attraction search query - includes the tool call directly"""
        keywords = []
        if request.preferences:
            # Use only the first preference as the keyword
            keywords = request.preferences[0]
        else:
            keywords = "attractions"

        # Return the tool call format directly
        query = f"Please use the amap_maps_text_search tool to search for attractions in {request.city} related to {keywords}.\n[TOOL_CALL:amap_maps_text_search:keywords={keywords},city={request.city}]"
        return query

    def _build_planner_query(self, request: TripRequest, attractions: str, weather: str, hotels: str = "") -> str:
        """Build the itinerary planning query"""
        query = f"""Please generate a {request.travel_days}-day trip plan for {request.city} based on the following information:

**Basic information:**
- City: {request.city}
- Dates: {request.start_date} to {request.end_date}
- Days: {request.travel_days}
- Transportation: {request.transportation}
- Accommodation: {request.accommodation}
- Preferences: {', '.join(request.preferences) if request.preferences else 'None'}

**Attraction information:**
{attractions}

**Weather information:**
{weather}

**Hotel information:**
{hotels}

**Requirements:**
1. Schedule 2-3 attractions per day
2. Every day must include breakfast, lunch and dinner
3. Recommend one specific hotel per day (chosen from the hotel information)
3. Consider the distance between attractions and the transportation mode
4. Return complete data in JSON format
5. The longitude and latitude of each attraction must be real and accurate
"""
        if request.free_text_input:
            query += f"\n**Additional Requirements:** {request.free_text_input}"

        return query
    
    def _parse_response(self, response: str, request: TripRequest) -> TripPlan:
        """
        Parse the agent response
        
        Args:
            response: Agent response text
            request: Original request
            
        Returns:
            Trip plan
        """
        try:
            # Try to extract JSON from the response
            # Look for a JSON code block
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            elif "```" in response:
                json_start = response.find("```") + 3
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            elif "{" in response and "}" in response:
                # Look for a JSON object directly
                json_start = response.find("{")
                json_end = response.rfind("}") + 1
                json_str = response[json_start:json_end]
            else:
                raise ValueError("No JSON data found in the response")
            
            # Parse the JSON
            data = json.loads(json_str)
            
            # Convert to a TripPlan object
            trip_plan = TripPlan(**data)
            
            return trip_plan
            
        except Exception as e:
            print(f"⚠️  Failed to parse the response: {str(e)}")
            print(f"   Falling back to the backup plan")
            return self._create_fallback_plan(request)
    
    def _create_fallback_plan(self, request: TripRequest) -> TripPlan:
        """Create a fallback plan (used when the agents fail)"""
        from datetime import datetime, timedelta
        
        # Parse the dates
        start_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        
        # Create the daily itineraries
        days = []
        for i in range(request.travel_days):
            current_date = start_date + timedelta(days=i)
            
            day_plan = DayPlan(
                date=current_date.strftime("%Y-%m-%d"),
                day_index=i,
                description=f"Day {i+1} itinerary",
                transportation=request.transportation,
                accommodation=request.accommodation,
                attractions=[
                    Attraction(
                        name=f"{request.city} Attraction {j+1}",
                        address=f"{request.city}",
                        location=Location(longitude=116.4 + i*0.01 + j*0.005, latitude=39.9 + i*0.01 + j*0.005),
                        visit_duration=120,
                        description=f"A famous attraction in {request.city}",
                        category="Attraction"
                    )
                    for j in range(2)
                ],
                meals=[
                    Meal(type="breakfast", name=f"Day {i+1} breakfast", description="Local specialty breakfast"),
                    Meal(type="lunch", name=f"Day {i+1} lunch", description="Lunch recommendation"),
                    Meal(type="dinner", name=f"Day {i+1} dinner", description="Dinner recommendation")
                ]
            )
            days.append(day_plan)
        
        return TripPlan(
            city=request.city,
            start_date=request.start_date,
            end_date=request.end_date,
            days=days,
            weather_info=[],
            overall_suggestions=f"This is your {request.travel_days}-day itinerary for {request.city}. We recommend checking the opening hours of each attraction in advance."
        )


# Global multi-agent system instance
_multi_agent_planner = None


def get_trip_planner_agent() -> MultiAgentTripPlanner:
    """Get the multi-agent trip planning system instance (singleton)"""
    global _multi_agent_planner

    if _multi_agent_planner is None:
        _multi_agent_planner = MultiAgentTripPlanner()

    return _multi_agent_planner

