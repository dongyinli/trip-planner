"""Map service API routes"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ...models.schemas import (
    POISearchRequest,
    POISearchResponse,
    RouteRequest,
    RouteResponse,
    WeatherResponse
)
from ...services.amap_service import get_amap_service

router = APIRouter(prefix="/map", tags=["Map Service"])


@router.get(
    "/poi",
    response_model=POISearchResponse,
    summary="Search POIs",
    description="Search POIs (points of interest) by keyword"
)
async def search_poi(
    keywords: str = Query(..., description="Search keywords", example="Forbidden City"),
    city: str = Query(..., description="City", example="Beijing"),
    citylimit: bool = Query(True, description="Whether to restrict results to the city")
):
    """
    Search POIs
    
    Args:
        keywords: Search keywords
        city: City
        citylimit: Whether to restrict results to the city
        
    Returns:
        POI search results
    """
    try:
        # Get the service instance
        service = get_amap_service()
        
        # Search POIs
        pois = service.search_poi(keywords, city, citylimit)
        
        return POISearchResponse(
            success=True,
            message="POI search succeeded",
            data=pois
        )
        
    except Exception as e:
        print(f"❌ POI search failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"POI search failed: {str(e)}"
        )


@router.get(
    "/weather",
    response_model=WeatherResponse,
    summary="Query the weather",
    description="Query weather information for the given city"
)
async def get_weather(
    city: str = Query(..., description="City name", example="Beijing")
):
    """
    Query the weather
    
    Args:
        city: City name
        
    Returns:
        Weather information
    """
    try:
        # Get the service instance
        service = get_amap_service()
        
        # Query the weather
        weather_info = service.get_weather(city)
        
        return WeatherResponse(
            success=True,
            message="Weather query succeeded",
            data=weather_info
        )
        
    except Exception as e:
        print(f"❌ Weather query failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Weather query failed: {str(e)}"
        )


@router.post(
    "/route",
    response_model=RouteResponse,
    summary="Plan a route",
    description="Plan a route between two points"
)
async def plan_route(request: RouteRequest):
    """
    Plan a route
    
    Args:
        request: Route planning request
        
    Returns:
        Route information
    """
    try:
        # Get the service instance
        service = get_amap_service()
        
        # Plan a route
        route_info = service.plan_route(
            origin_address=request.origin_address,
            destination_address=request.destination_address,
            origin_city=request.origin_city,
            destination_city=request.destination_city,
            route_type=request.route_type
        )
        
        return RouteResponse(
            success=True,
            message="Route planning succeeded",
            data=route_info
        )
        
    except Exception as e:
        print(f"❌ Route planning failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Route planning failed: {str(e)}"
        )


@router.get(
    "/health",
    summary="Health check",
    description="Check whether the map service is healthy"
)
async def health_check():
    """Health check"""
    try:
        # Check whether the service is available
        service = get_amap_service()
        
        return {
            "status": "healthy",
            "service": "map-service",
            "mcp_tools_count": len(service.mcp_tool._available_tools)
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Service unavailable: {str(e)}"
        )

