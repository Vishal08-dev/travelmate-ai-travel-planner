
import os
import re
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.schemas.itinerary import (
    ItineraryActivity,
    ItineraryDay,
    ItineraryOutput,
)

load_dotenv()

INDIA_TIMEZONE = ZoneInfo("Asia/Kolkata")

SYSTEM_PROMPT = """
You are the Itinerary Agent of TravelMate.

Create a practical day-wise travel itinerary.

STRICT RULES:

1. Generate exactly the requested number of days.
2. Day numbering must start at 1 and be consecutive.
3. Dates must start from the requested start date and be consecutive.
4. Use ONLY attractions supplied in the input.
5. Copy the exact attraction name into related_attraction.
6. Do not invent attractions, addresses, prices or opening hours.
7. Distribute available attractions across the requested days.
8. Consider traveller interests and special requirements.
9. Use sensible proposed activity times.
10. If information is insufficient, include free time.
11. Do not claim proposed schedules are confirmed bookings.
12. Keep the summary concise.
13. Never invent accommodation or transport details.
14. Activity times must be valid timestamps.
15. Use the requested itinerary date for each activity.

IMPORTANT:

The supplied attraction list is the complete list of permitted
places.

Never use general city names, neighbourhoods, markets or other
locations as attractions unless they explicitly appear in that list.

For free time, use:
- title: Free time
- related_attraction: null
- location: No specific location

Return structured output only.
"""


api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError(
        "OPENROUTER_API_KEY is missing from environment variables."
    )


model = ChatOpenAI(
    model=os.getenv(
        "ITINERARY_MODEL",
        "nvidia/nemotron-3.5-super-vl:free"
    ),
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
    temperature=0.2,
    timeout=90,
    max_retries=1,
)

itinerary_model = model.with_structured_output(
    ItineraryOutput,
    method="json_schema",
    strict=True,
)


# ---------------- ATTRACTION VALIDATION ----------------

def normalize_name(value: str) -> str:
    """Normalize names for exact comparison."""

    return re.sub(
        r"[^a-z0-9]+",
        "",
        value.casefold()
    )


def prepare_attractions(attractions: list[dict]) -> dict:
    """
    Build an allowlist using actual Research Agent attraction records.
    """

    verified = {}

    for attraction in attractions:

        if not isinstance(attraction, dict):
            continue

        name = attraction.get("name")

        if not isinstance(name, str) or not name.strip():
            continue

        key = normalize_name(name)

        if not key:
            continue

        verified[key] = {
            "name": name.strip(),
            "description": attraction.get("description"),
            "latitude": attraction.get("latitude"),
            "longitude": attraction.get("longitude"),
        }

    return verified


def find_verified_attraction(
    activity: ItineraryActivity,
    verified_attractions: dict
):
    """
    An activity is accepted only when its related attraction
    matches an actual Research Agent record.
    """

    candidates = [
        activity.related_attraction,
        activity.title,
        activity.location,
    ]

    for candidate in candidates:

        if not isinstance(candidate, str):
            continue

        key = normalize_name(candidate)

        if key in verified_attractions:
            return verified_attractions[key]

    return None


def is_free_time(activity: ItineraryActivity) -> bool:

    title = normalize_name(activity.title)

    allowed_titles = {
        "freetime",
        "rest",
        "resttime",
        "break",
        "leisuretime",
        "relaxation",
    }

    return (
        title in allowed_titles
        and activity.related_attraction is None
    )


def create_free_time_activity(
    actual_date: date,
    start_time: datetime | None = None,
    end_time: datetime | None = None
) -> ItineraryActivity:

    start = start_time or datetime.combine(
        actual_date,
        time(10, 0),
        tzinfo=INDIA_TIMEZONE
    )

    end = end_time or datetime.combine(
        actual_date,
        time(12, 0),
        tzinfo=INDIA_TIMEZONE
    )

    if end <= start:
        end = start + timedelta(hours=2)

    return ItineraryActivity(
        title="Free time",
        description=(
            "Flexible time for rest or personal activities. "
            "No specific attraction has been scheduled."
        ),
        location="No specific location",
        start_time=start,
        end_time=end,
        estimated_duration_minutes=int(
            (end - start).total_seconds() / 60
        ),
        related_attraction=None,
    )


def validate_itinerary_attractions(
    result: ItineraryOutput,
    verified_attractions: dict,
    start_date: date,
    duration_days: int
) -> ItineraryOutput:
    """
    Remove unsupported places and retain only verified attractions.
    """

    corrected_days = []

    for index in range(duration_days):

        actual_date = start_date + timedelta(days=index)

        day = result.days[index]

        valid_activities = []

        for activity in day.activities:

            # Explicit free-time activities are allowed.
            if is_free_time(activity):
                activity.location = "No specific location"
                valid_activities.append(activity)
                continue

            verified = find_verified_attraction(
                activity,
                verified_attractions
            )

            # Never allow an unsupported location.
            if verified is None:
                continue

            # Replace generated location details with verified data.
            activity.title = f"Visit {verified['name']}"

            activity.location = verified["name"]

            activity.related_attraction = verified["name"]

            activity.description = (
                verified["description"]
                or f"Visit {verified['name']}."
            )

            valid_activities.append(activity)

        # If the model generated only invented locations,
        # provide free time instead of fabricated attractions.
        if not valid_activities:
            valid_activities.append(
                create_free_time_activity(actual_date)
            )

        corrected_days.append(
            ItineraryDay(
                day_number=index + 1,
                date=actual_date,
                activities=valid_activities,
            )
        )

    result.days = corrected_days

    return result


# ---------------- TIME NORMALIZATION ----------------

def normalize_activity_time(
    activity_time: datetime | None,
    actual_date: date
) -> datetime | None:

    if activity_time is None:
        return None

    if activity_time.tzinfo is not None:
        clock_time = activity_time.astimezone(
            INDIA_TIMEZONE
        ).timetz()
    else:
        clock_time = time(
            hour=activity_time.hour,
            minute=activity_time.minute,
            second=activity_time.second,
            tzinfo=INDIA_TIMEZONE
        )

    return datetime.combine(actual_date, clock_time)


def correct_itinerary_dates(
    result: ItineraryOutput,
    start_date: date
) -> ItineraryOutput:

    for index, day in enumerate(result.days):

        actual_date = start_date + timedelta(days=index)

        day.day_number = index + 1
        day.date = actual_date

        for activity in day.activities:

            activity.start_time = normalize_activity_time(
                activity.start_time,
                actual_date
            )

            activity.end_time = normalize_activity_time(
                activity.end_time,
                actual_date
            )

            if (
                activity.start_time
                and activity.end_time
                and activity.end_time <= activity.start_time
            ):
                activity.end_time += timedelta(days=1)

    return result


# ---------------- ITINERARY GENERATION ----------------

async def generate_itinerary(
    destination: str,
    start_date: str,
    duration_days: int,
    travellers: int,
    interests: list[str],
    attractions: list[dict],
    accommodation: dict | None = None,
    transport: dict | None = None,
    special_requirements: str | None = None
):

    requested_start_date = date.fromisoformat(start_date)

    if duration_days <= 0:
        raise ValueError("Trip duration must be greater than zero.")

    verified_attractions = prepare_attractions(attractions)

    # No verified attractions: do not ask the LLM to invent any.
    if not verified_attractions:

        days = []

        for index in range(duration_days):

            actual_date = requested_start_date + timedelta(
                days=index
            )

            days.append(
                ItineraryDay(
                    day_number=index + 1,
                    date=actual_date,
                    activities=[
                        create_free_time_activity(actual_date)
                    ]
                )
            )

        fallback = ItineraryOutput(
            destination=destination,
            days=days,
            summary=(
                "A basic itinerary has been prepared. "
                "No verified attractions were available, "
                "so free time is suggested."
            )
        )

        return fallback.model_dump(mode="json")

    # Send only verified attraction information to the LLM.
    attraction_context = list(
        verified_attractions.values()
    )

    prompt = f"""
Create a travel itinerary using the following information.

Destination: {destination}
Start date: {start_date}
Duration: {duration_days} days
Number of travellers: {travellers}
Interests: {interests}
Special requirements: {special_requirements}

Verified attractions:
{attraction_context}

Accommodation information:
{accommodation}

Transport information:
{transport}

Create exactly {duration_days} days.

For every attraction activity, copy its exact name into
the related_attraction field.

Do not create any attraction not present in the verified list.

If there are insufficient attractions, use free time.

Use India local time (Asia/Kolkata).
"""

    result = await itinerary_model.ainvoke([
        ("system", SYSTEM_PROMPT),
        ("human", prompt)
    ])

    if len(result.days) != duration_days:
        raise ValueError(
            f"Expected {duration_days} itinerary days, "
            f"but received {len(result.days)}."
        )

    # Correct dates before validating and sanitizing activities.
    result = correct_itinerary_dates(
        result,
        requested_start_date
    )

    # Remove every attraction not supported by research.
    result = validate_itinerary_attractions(
        result=result,
        verified_attractions=verified_attractions,
        start_date=requested_start_date,
        duration_days=duration_days,
    )

    # Set destination from the original user request.
    result.destination = destination

    return ItineraryOutput.model_validate(
        result.model_dump()
    ).model_dump(mode="json")
