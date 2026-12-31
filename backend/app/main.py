
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas.trip import TripRequest
from app.graph.workflow import travel_graph


app = FastAPI(
    title="TravelMate",
    description="AI-powered family-friendly travel planner",
    version="1.0.0"
)


# ---------------- CORS CONFIGURATION ----------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------- BASIC ENDPOINTS ----------------

@app.get("/")
def home():
    return {
        "message": "Welcome to TravelMate"
    }


@app.get("/api/health")
def health():
    return {
        "status": "running",
        "application": "TravelMate"
    }


# ---------------- TRIP VALIDATION ----------------

@app.post("/api/trips/validate")
def validate_trip(trip: TripRequest):
    return {
        "message": "Trip request is valid",
        "trip": trip.model_dump(mode="json")
    }


# ---------------- MAIN AI TRIP PLANNING ----------------

@app.post("/api/trips/plan")
async def plan_complete_trip(trip: TripRequest):

    thread_id = str(uuid4())

    initial_state = {
        "trip_request": trip.model_dump(mode="json"),
        "agents_to_run": [],
        "execution_groups": [],
        "revision_count": 0,
        "current_group": 0,
        "workflow_status": "IN_PROGRESS",
        "errors": []
    }

    try:
        result = await travel_graph.ainvoke(
            initial_state,
            config={
                "configurable": {
                    "thread_id": thread_id
                }
            }
        )

        response = {
            "trip_id": thread_id,

            "workflow_status": result.get(
                "workflow_status",
                "COMPLETED"
            ),

            "trip_request": result.get("trip_request"),

            "planner": {
                "reasoning": result.get("planner_reasoning"),
                "agents_to_run": result.get("agents_to_run", []),
                "execution_groups": result.get("execution_groups", [])
            },

            "results": {
                "transport": result.get("transport_result"),
                "accommodation": result.get("accommodation_result"),
                "research": result.get("research_result"),
                "budget": result.get("budget_result"),
                "itinerary": result.get("itinerary_result")
            },

            "judge": result.get("judge_result"),

            "missing_information": result.get(
                "missing_information", []
            ),

            "errors": result.get("errors", [])
        }

        return response

    except Exception as error:
        print(f"Trip planning workflow failed: {error}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Trip planning workflow failed",
                "error": str(error),
                "trip_id": thread_id
            }
        )
