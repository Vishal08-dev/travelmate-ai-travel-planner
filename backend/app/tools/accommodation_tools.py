from langchain.tools import tool

from app.services.accommodation import search_accommodations


@tool
async def search_accommodation_options(
    destination: str,
    check_in_date: str,
    check_out_date: str,
    adults: int = 2,
    children: int = 0,
    children_ages: list[int] | None = None
):
    """Search accommodation options using provider data. Provide one age for each child."""

    return await search_accommodations(
        destination=destination,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        adults=adults,
        children=children,
        children_ages=children_ages
    )


accommodation_tools = [
    search_accommodation_options
]