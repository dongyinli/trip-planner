"""Trip planning API routes"""

from fastapi import APIRouter, HTTPException
from ...models.schemas import (
    TripRequest,
    TripPlanResponse,
    ErrorResponse
)
from ...agents.trip_planner_agent import get_trip_planner_agent

router = APIRouter(prefix="/trip", tags=["Trip Planning"])


@router.post(
    "/plan",
    response_model=TripPlanResponse,
    summary="Generate a trip plan",
    description="Generate a detailed trip plan from the user's travel requirements"
)
async def plan_trip(request: TripRequest):
    """
    Generate a trip plan

    Args:
        request: Trip request parameters

    Returns:
        Trip plan response
    """
    try:
        print(f"\n{'='*60}")
        print(f"📥 Received a trip planning request:")
        print(f"   City: {request.city}")
        print(f"   Dates: {request.start_date} - {request.end_date}")
        print(f"   Days: {request.travel_days}")
        print(f"{'='*60}\n")

        # Get the agent instance
        print("🔄 Getting the multi-agent system instance...")
        agent = get_trip_planner_agent()

        # Generate a trip plan
        print("🚀 Generating the trip plan...")
        trip_plan = agent.plan_trip(request)

        print("✅ Trip plan generated successfully, returning the response\n")

        return TripPlanResponse(
            success=True,
            message="Trip plan generated successfully",
            data=trip_plan
        )

    except Exception as e:
        print(f"❌ Failed to generate the trip plan: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate the trip plan: {str(e)}"
        )


@router.get(
    "/health",
    summary="Health check",
    description="Check whether the trip planning service is healthy"
)
async def health_check():
    """Health check"""
    try:
        # Check whether the agent is available
        agent = get_trip_planner_agent()
        
        return {
            "status": "healthy",
            "service": "trip-planner",
            "agent_name": agent.agent.name,
            "tools_count": len(agent.agent.list_tools())
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Service unavailable: {str(e)}"
        )

