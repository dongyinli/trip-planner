# HelloAgents Smart Travel Assistant 🌍✈️

A smart trip planning assistant built on the HelloAgents framework. It integrates the Amap (Gaode Maps) MCP service to generate personalized trip plans.

## ✨ Features

- 🤖 **AI-powered trip planning**: Uses SimpleAgent from the HelloAgents framework to generate detailed multi-day itineraries
- 🗺️ **Amap integration**: Connects to Amap services over the MCP protocol, with support for attraction search, route planning and weather queries
- 🧠 **Smart tool calling**: The agent automatically calls Amap MCP tools to get real-time POI, route and weather information
- 🎨 **Modern frontend**: Vue3 + TypeScript + Vite, with a responsive design and a smooth user experience
- 📱 **Complete functionality**: Includes recommendations for accommodation, transportation, meals and attraction visit times

## 🏗️ Tech Stack

### Backend
- **Framework**: HelloAgents (based on SimpleAgent)
- **API**: FastAPI
- **MCP tool**: amap-mcp-server (Amap)
- **LLM**: Supports multiple LLM providers (OpenAI, DeepSeek, etc.)

### Frontend
- **Framework**: Vue 3 + TypeScript
- **Build tool**: Vite
- **UI component library**: Ant Design Vue
- **Map service**: Amap JavaScript API
- **HTTP client**: Axios

## 📁 Project Structure

```
helloagents-trip-planner/
├── backend/                    # Backend service
│   ├── app/
│   │   ├── agents/            # Agent implementation
│   │   │   └── trip_planner_agent.py
│   │   ├── api/               # FastAPI routes
│   │   │   ├── main.py
│   │   │   └── routes/
│   │   │       ├── trip.py
│   │   │       └── map.py
│   │   ├── services/          # Service layer
│   │   │   ├── amap_service.py
│   │   │   └── llm_service.py
│   │   ├── models/            # Data models
│   │   │   └── schemas.py
│   │   └── config.py          # Configuration management
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/                   # Frontend application
│   ├── src/
│   │   ├── components/        # Vue components
│   │   ├── services/          # API services
│   │   ├── types/             # TypeScript types
│   │   └── views/             # Page views
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 16+
- Amap API keys (Web Service API and Web (JS API))
- LLM API key (OpenAI, DeepSeek, etc.)

### Backend Setup

1. Go to the backend directory
```bash
cd backend
```

2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Configure environment variables
```bash
cp .env.example .env
# Edit the .env file and fill in your API keys
```

5. Start the backend service
```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Go to the frontend directory
```bash
cd frontend
```

2. Install dependencies
```bash
npm install
```

3. Configure environment variables
```bash
# Create the .env file, then fill in the Amap Web API Key and Web JS API Key
cp .env.example .env
```

4. Start the development server
```bash
npm run dev
```

5. Open `http://localhost:5173` in your browser

## 📝 Usage Guide

1. Fill in your trip information on the home page:
   - Destination city
   - Travel dates and number of days
   - Transportation preference
   - Accommodation preference
   - Travel style tags

2. Click the "Start Planning My Trip" button

3. The system will:
   - Call the HelloAgents agent to generate an initial plan
   - Have the agent automatically call Amap MCP tools to search for attractions
   - Have the agent get weather information and plan routes
   - Combine all the information into a complete itinerary

4. View the results:
   - Detailed daily itinerary
   - Attraction information and map markers
   - Transportation route planning
   - Weather forecast
   - Meal recommendations

## 🔧 Core Implementation

### HelloAgents Agent Integration

```python
from hello_agents import SimpleAgent, HelloAgentsLLM
from hello_agents.tools import MCPTool

# Create the Amap MCP tool
amap_tool = MCPTool(
    name="amap",
    server_command=["uvx", "amap-mcp-server"],
    env={"AMAP_MAPS_API_KEY": "your_api_key"},
    auto_expand=True
)

# Create the trip planning agent
agent = SimpleAgent(
    name="Trip Planning Assistant",
    llm=HelloAgentsLLM(),
    system_prompt="You are a professional trip planning assistant..."
)

# Add the tool
agent.add_tool(amap_tool)
```

### MCP Tool Calls

The agent can automatically call the following Amap MCP tools:
- `maps_text_search`: Search for attraction POIs
- `maps_weather`: Query the weather
- `maps_direction_walking_by_address`: Plan walking routes
- `maps_direction_driving_by_address`: Plan driving routes
- `maps_direction_transit_integrated_by_address`: Plan public transit routes

## 📄 API Documentation

After starting the backend service, visit `http://localhost:8000/docs` for the full API documentation.

Main endpoints:
- `POST /api/trip/plan` - Generate a trip plan
- `GET /api/map/poi` - Search POIs
- `GET /api/map/weather` - Query the weather
- `POST /api/map/route` - Plan a route
