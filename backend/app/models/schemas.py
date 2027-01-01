"""Data model definitions"""

from typing import List, Optional, Union
from pydantic import BaseModel, Field, field_validator
from datetime import date


# ============ Request models ============

class TripRequest(BaseModel):
    """Trip planning request"""
    city: str = Field(..., description="Destination city", example="Beijing")
    start_date: str = Field(..., description="Start date YYYY-MM-DD", example="2025-06-01")
    end_date: str = Field(..., description="End date YYYY-MM-DD", example="2025-06-03")
    travel_days: int = Field(..., description="Trip days", ge=1, le=30, example=3)
    transportation: str = Field(..., description="Transportation", example="Public Transit")
    accommodation: str = Field(..., description="Accommodation preference", example="Budget Hotel")
    preferences: List[str] = Field(default=[], description="Travel preference tags", example=["History and Culture", "Food"])
    free_text_input: Optional[str] = Field(default="", description="Additional Requirements", example="I would like to visit more museums")
    
    class Config:
        json_schema_extra = {
            "example": {
                "city": "Beijing",
                "start_date": "2025-06-01",
                "end_date": "2025-06-03",
                "travel_days": 3,
                "transportation": "Public Transit",
                "accommodation": "Budget Hotel",
                "preferences": ["History and Culture", "Food"],
                "free_text_input": "I would like to visit more museums"
            }
        }


class POISearchRequest(BaseModel):
    """POI search request"""
    keywords: str = Field(..., description="Search keywords", example="Forbidden City")
    city: str = Field(..., description="City", example="Beijing")
    citylimit: bool = Field(default=True, description="Whether to restrict results to the city")


class RouteRequest(BaseModel):
    """Route planning request"""
    origin_address: str = Field(..., description="Origin address", example="No. 6 Futong East Street, Chaoyang District, Beijing")
    destination_address: str = Field(..., description="Destination address", example="No. 10 Shangdi 10th Street, Haidian District, Beijing")
    origin_city: Optional[str] = Field(default=None, description="Origin city")
    destination_city: Optional[str] = Field(default=None, description="Destination city")
    route_type: str = Field(default="walking", description="Route type: walking/driving/transit")


# ============ Response models ============

class Location(BaseModel):
    """Geographic location"""
    longitude: float = Field(..., description="Longitude")
    latitude: float = Field(..., description="Latitude")


class Attraction(BaseModel):
    """Attraction information"""
    name: str = Field(..., description="Attraction name")
    address: str = Field(..., description="Address")
    location: Location = Field(..., description="Longitude/latitude coordinates")
    visit_duration: int = Field(..., description="Suggested visit duration (minutes)")
    description: str = Field(..., description="Attraction description")
    category: Optional[str] = Field(default="Attraction", description="Attraction category")
    rating: Optional[float] = Field(default=None, description="Rating")
    photos: Optional[List[str]] = Field(default_factory=list, description="List of attraction image URLs")
    poi_id: Optional[str] = Field(default="", description="POI ID")
    image_url: Optional[str] = Field(default=None, description="Image URL")
    ticket_price: int = Field(default=0, description="Ticket price (CNY)")


class Meal(BaseModel):
    """Meal information"""
    type: str = Field(..., description="Meal type: breakfast/lunch/dinner/snack")
    name: str = Field(..., description="Meal name")
    address: Optional[str] = Field(default=None, description="Address")
    location: Optional[Location] = Field(default=None, description="Longitude/latitude coordinates")
    description: Optional[str] = Field(default=None, description="Description")
    estimated_cost: int = Field(default=0, description="Estimated cost (CNY)")


class Hotel(BaseModel):
    """Hotel information"""
    name: str = Field(..., description="Hotel name")
    address: str = Field(default="", description="Hotel address")
    location: Optional[Location] = Field(default=None, description="Hotel location")
    price_range: str = Field(default="", description="Price range")
    rating: str = Field(default="", description="Rating")
    distance: str = Field(default="", description="Distance to attractions")
    type: str = Field(default="", description="Hotel type")
    estimated_cost: int = Field(default=0, description="Estimated cost (CNY per night)")


class DayPlan(BaseModel):
    """Single-day itinerary"""
    date: str = Field(..., description="Date YYYY-MM-DD")
    day_index: int = Field(..., description="Day index (starting from 0)")
    description: str = Field(..., description="Description of the day's itinerary")
    transportation: str = Field(..., description="Transportation")
    accommodation: str = Field(..., description="Accommodation")
    hotel: Optional[Hotel] = Field(default=None, description="Recommended hotel")
    attractions: List[Attraction] = Field(default=[], description="List of attractions")
    meals: List[Meal] = Field(default=[], description="List of meals")


class WeatherInfo(BaseModel):
    """Weather information"""
    date: str = Field(..., description="Date YYYY-MM-DD")
    day_weather: str = Field(default="", description="Daytime weather")
    night_weather: str = Field(default="", description="Nighttime weather")
    day_temp: Union[int, str] = Field(default=0, description="Daytime temperature")
    night_temp: Union[int, str] = Field(default=0, description="Nighttime temperature")
    wind_direction: str = Field(default="", description="Wind direction")
    wind_power: str = Field(default="", description="Wind power")

    @field_validator('day_temp', 'night_temp', mode='before')
    @classmethod
    def parse_temperature(cls, v):
        """Parse the temperature, removing units such as °C"""
        if isinstance(v, str):
            # Remove unit symbols such as °C and U+2103 (single-character degree Celsius)
            v = v.replace('°C', '').replace('\u2103', '').replace('°', '').strip()
            try:
                return int(v)
            except ValueError:
                return 0
        return v


class Budget(BaseModel):
    """Budget information"""
    total_attractions: int = Field(default=0, description="Total attraction ticket cost")
    total_hotels: int = Field(default=0, description="Total hotel cost")
    total_meals: int = Field(default=0, description="Total meal cost")
    total_transportation: int = Field(default=0, description="Total transportation cost")
    total: int = Field(default=0, description="Total cost")


class TripPlan(BaseModel):
    """Trip plan"""
    city: str = Field(..., description="Destination city")
    start_date: str = Field(..., description="Start date")
    end_date: str = Field(..., description="End date")
    days: List[DayPlan] = Field(..., description="Daily itinerary")
    weather_info: List[WeatherInfo] = Field(default=[], description="Weather information")
    overall_suggestions: str = Field(..., description="Overall suggestions")
    budget: Optional[Budget] = Field(default=None, description="Budget information")


class TripPlanResponse(BaseModel):
    """Trip plan response"""
    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: Optional[TripPlan] = Field(default=None, description="Trip plan data")


class POIInfo(BaseModel):
    """POI information"""
    id: str = Field(..., description="POI ID")
    name: str = Field(..., description="Name")
    type: str = Field(..., description="Type")
    address: str = Field(..., description="Address")
    location: Location = Field(..., description="Longitude/latitude coordinates")
    tel: Optional[str] = Field(default=None, description="Phone number")


class POISearchResponse(BaseModel):
    """POI search response"""
    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: List[POIInfo] = Field(default=[], description="List of POIs")


class RouteInfo(BaseModel):
    """Route information"""
    distance: float = Field(..., description="Distance (meters)")
    duration: int = Field(..., description="Duration (seconds)")
    route_type: str = Field(..., description="Route type")
    description: str = Field(..., description="Route description")


class RouteResponse(BaseModel):
    """Route planning response"""
    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: Optional[RouteInfo] = Field(default=None, description="Route information")


class WeatherResponse(BaseModel):
    """Weather query response"""
    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: List[WeatherInfo] = Field(default=[], description="Weather information")


# ============ Error response ============

class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = Field(default=False, description="Whether the request succeeded")
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Error code")

