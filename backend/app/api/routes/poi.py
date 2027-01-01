"""POI-related API routes"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from ...services.amap_service import get_amap_service
from ...services.unsplash_service import get_unsplash_service

router = APIRouter(prefix="/poi", tags=["POI"])


class POIDetailResponse(BaseModel):
    """POI detail response"""
    success: bool
    message: str
    data: Optional[dict] = None


@router.get(
    "/detail/{poi_id}",
    response_model=POIDetailResponse,
    summary="Get POI details",
    description="Get detailed information by POI ID, including images"
)
async def get_poi_detail(poi_id: str):
    """
    Get POI details
    
    Args:
        poi_id: POI ID
        
    Returns:
        POI detail response
    """
    try:
        amap_service = get_amap_service()
        
        # Call the Amap POI detail API
        result = amap_service.get_poi_detail(poi_id)
        
        return POIDetailResponse(
            success=True,
            message="POI details retrieved successfully",
            data=result
        )
        
    except Exception as e:
        print(f"❌ Failed to get POI details: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get POI details: {str(e)}"
        )


@router.get(
    "/search",
    summary="Search POIs",
    description="Search POIs by keyword"
)
async def search_poi(keywords: str, city: str = "Beijing"):
    """
    Search POIs

    Args:
        keywords: Search keywords
        city: City name

    Returns:
        Search results
    """
    try:
        amap_service = get_amap_service()
        result = amap_service.search_poi(keywords, city)

        return {
            "success": True,
            "message": "Search succeeded",
            "data": result
        }

    except Exception as e:
        print(f"❌ POI search failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"POI search failed: {str(e)}"
        )


@router.get(
    "/photo",
    summary="Get an attraction photo",
    description="Get a photo from Unsplash by attraction name"
)
async def get_attraction_photo(name: str):
    """
    Get an attraction photo

    Args:
        name: Attraction name

    Returns:
        Image URL
    """
    try:
        unsplash_service = get_unsplash_service()

        # Search for an attraction photo
        photo_url = unsplash_service.get_photo_url(f"{name} China landmark")

        if not photo_url:
            # If nothing is found, retry with only the attraction name
            photo_url = unsplash_service.get_photo_url(name)

        return {
            "success": True,
            "message": "Photo retrieved successfully",
            "data": {
                "name": name,
                "photo_url": photo_url
            }
        }

    except Exception as e:
        print(f"❌ Failed to get the attraction photo: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get the attraction photo: {str(e)}"
        )

