from decimal import Decimal, InvalidOperation
from typing import Any


IDENTIFIER_FIELDS = (
    "property_token",
    "departure_token",
    "flight_number",
    "train_number",
    "train_no",
    "service_id",
    "trip_id",
    "id",
)


def _normalise(value: Any) -> str:
    if value is None:
        return ""

    return " ".join(str(value).casefold().split())


def _walk_dicts(value: Any):
    """Walk nested provider data without treating the wrapper as an option."""

    if isinstance(value, dict):
        yield value

        for child in value.values():
            yield from _walk_dicts(child)

    elif isinstance(value, list):
        for child in value:
            yield from _walk_dicts(child)


def _tool_data(result: dict | None) -> list[Any]:
    if not isinstance(result, dict):
        return []

    return [
        item.get("data")
        for item in result.get("tool_results", [])
        if isinstance(item, dict)
    ]


def _accommodation_records(result: dict | None) -> list[dict]:
    records = []

    for data in _tool_data(result):
        for item in _walk_dicts(data):

            properties = item.get("properties")

            if isinstance(properties, list):
                records.extend(
                    property_record
                    for property_record in properties
                    if isinstance(property_record, dict)
                )

    # Remove duplicates while preserving provider order.
    unique = []

    for record in records:
        if record not in unique:
            unique.append(record)

    return unique


def _transport_records(result: dict | None) -> list[dict]:
    records = []

    for data in _tool_data(result):
        for item in _walk_dicts(data):

            has_identifier = any(
                item.get(key) is not None
                for key in IDENTIFIER_FIELDS
            )

            is_car_route = all(
                item.get(key)
                for key in ("provider", "origin", "destination")
            )

            has_named_option = any(
                item.get(key)
                for key in ("airline", "train_name", "name")
            )

            if has_identifier or is_car_route or has_named_option:
                records.append(item)

    unique = []

    for record in records:
        if record not in unique:
            unique.append(record)

    return unique


def _match_record(
    recommendation: dict | None,
    records: list[dict],
    category: str
):
    if not isinstance(recommendation, dict):
        return None

    # First try matching exact provider identifiers.
    for field in IDENTIFIER_FIELDS:

        wanted = recommendation.get(field)

        if wanted is None:
            continue

        for record in records:

            actual = record.get(field)

            if actual is not None and str(actual) == str(wanted):
                return record

    # Accommodation fallback matching.
    if category == "ACCOMMODATION":

        wanted_name = _normalise(
            recommendation.get("name")
        )

        if not wanted_name:
            return None

        candidates = [
            record
            for record in records
            if _normalise(record.get("name")) == wanted_name
        ]

        if len(candidates) == 1:
            return candidates[0]

        # If multiple properties have the same name,
        # require matching total price and currency.
        for candidate in candidates:

            if (
                recommendation.get("total_price") is not None
                and str(recommendation.get("total_price"))
                == str(candidate.get("total_price"))
                and _normalise(
                    recommendation.get("currency", "INR")
                )
                == _normalise(
                    candidate.get("currency", "INR")
                )
            ):
                return candidate

        return None

    # Transport fallback matching.
    for record in records:

        # Road route matching.
        if (
            recommendation.get("provider")
            and _normalise(recommendation.get("provider"))
            == _normalise(record.get("provider"))
            and _normalise(recommendation.get("origin"))
            == _normalise(record.get("origin"))
            and _normalise(recommendation.get("destination"))
            == _normalise(record.get("destination"))
        ):
            return record

        # Flight/train matching.
        identity_fields = (
            "airline",
            "train_name",
            "name"
        )

        identity = next(
            (
                recommendation.get(key)
                for key in identity_fields
                if recommendation.get(key)
            ),
            None
        )

        record_identity = next(
            (
                record.get(key)
                for key in identity_fields
                if record.get(key)
            ),
            None
        )

        if identity and _normalise(identity) == _normalise(record_identity):

            number = (
                recommendation.get("flight_number")
                or recommendation.get("train_number")
                or recommendation.get("train_no")
            )

            record_number = (
                record.get("flight_number")
                or record.get("train_number")
                or record.get("train_no")
            )

            if number is None or str(number) == str(record_number):
                return record

    return None


def validate_recommendations(
    recommendations: dict,
    accommodation_result: dict | None,
    transport_result: dict | None,
) -> dict:
    """
    Replace LLM-copied options with matching original provider records.

    Unverified recommendations are removed.
    """

    result = dict(recommendations)

    warnings = list(result.get("warnings") or [])

    accommodation_records = _accommodation_records(
        accommodation_result
    )

    transport_records = _transport_records(
        transport_result
    )

    # Validate primary recommendations.
    recommendation_fields = (
        (
            "recommended_accommodation",
            accommodation_records,
            "ACCOMMODATION"
        ),
        (
            "recommended_transport",
            transport_records,
            "TRANSPORT"
        ),
    )

    for field, records, category in recommendation_fields:

        proposed = result.get(field)

        if proposed is None:
            continue

        verified = _match_record(
            proposed,
            records,
            category
        )

        result[field] = verified

        if verified is None:
            warnings.append(
                f"The recommended {category.lower()} option "
                "could not be matched to provider results and was removed."
            )

    # Validate alternative recommendations.
    alternative_fields = (
        (
            "alternative_accommodations",
            accommodation_records,
            "ACCOMMODATION"
        ),
        (
            "alternative_transport",
            transport_records,
            "TRANSPORT"
        ),
    )

    for field, records, category in alternative_fields:

        verified_options = []

        for proposed in result.get(field) or []:

            verified = _match_record(
                proposed,
                records,
                category
            )

            if (
                verified is not None
                and verified not in verified_options
            ):
                verified_options.append(verified)

            else:
                warnings.append(
                    f"An unverified {category.lower()} "
                    "alternative was removed."
                )

        result[field] = verified_options

    if (
        not result.get("recommended_accommodation")
        and not result.get("recommended_transport")
    ):
        result["status"] = "INSUFFICIENT_DATA"

    result["warnings"] = list(dict.fromkeys(warnings))

    return result


def calculate_budget(
    expenses: list[dict],
    maximum_budget: Decimal | int | float | str | None,
    currency: str = "INR",
) -> dict:
    """
    Calculate one proposed set of expenses using Decimal arithmetic.
    """

    currency = (currency or "INR").upper()

    if maximum_budget is None:
        return {
            "status": "UNKNOWN",
            "reason": "Maximum budget is missing.",
            "total_cost": None,
            "remaining_budget": None,
            "currency": currency,
        }

    try:
        budget = Decimal(str(maximum_budget))

        if not budget.is_finite() or budget <= 0:
            raise InvalidOperation

    except (InvalidOperation, ValueError, TypeError):

        return {
            "status": "UNKNOWN",
            "reason": "Maximum budget is invalid.",
            "total_cost": None,
            "remaining_budget": None,
            "currency": currency,
        }

    if not expenses:
        return {
            "status": "UNKNOWN",
            "reason": "No complete expense set was provided.",
            "total_cost": None,
            "maximum_budget": str(budget),
            "remaining_budget": None,
            "currency": currency,
        }

    total = Decimal("0")

    for expense in expenses:

        amount = expense.get("amount")

        if amount is None:
            return {
                "status": "UNKNOWN",
                "reason": (
                    f"Missing price for "
                    f"{expense.get('description', 'an expense')}."
                ),
                "total_cost": None,
                "maximum_budget": str(budget),
                "remaining_budget": None,
                "currency": currency,
            }

        expense_currency = str(
            expense.get("currency", currency)
        ).upper()

        if expense_currency != currency:
            return {
                "status": "UNKNOWN",
                "reason": (
                    "Expense currencies do not match "
                    "the budget currency."
                ),
                "total_cost": None,
                "maximum_budget": str(budget),
                "remaining_budget": None,
                "currency": currency,
            }

        try:
            value = Decimal(str(amount))

            if not value.is_finite() or value < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError, TypeError):

            return {
                "status": "UNKNOWN",
                "reason": "A provider returned an invalid price.",
                "total_cost": None,
                "maximum_budget": str(budget),
                "remaining_budget": None,
                "currency": currency,
            }

        total += value

    remaining = budget - total

    return {
        "status": (
            "WITHIN_BUDGET"
            if total <= budget
            else "OVER_BUDGET"
        ),
        "total_cost": str(total),
        "maximum_budget": str(budget),
        "remaining_budget": str(remaining),
        "currency": currency,
    }


def build_budget_analysis(
    recommendations: dict,
    maximum_budget,
    currency: str = "INR",
) -> dict:
    """
    Calculate a proposed scenario only when both recommended options
    have provider-quoted prices with a clear whole-trip basis.
    """

    accommodation = (
        recommendations.get("recommended_accommodation") or {}
    )

    transport = (
        recommendations.get("recommended_transport") or {}
    )

    expenses = []
    missing = []

    # Google Hotels total_price is the quoted total for the searched stay.
    hotel_total = accommodation.get("total_price")

    if hotel_total is None:

        missing.append(
            "Accommodation total price for the complete stay is unavailable."
        )

    else:

        expenses.append({
            "description": accommodation.get(
                "name",
                "Accommodation"
            ),
            "amount": hotel_total,
            "currency": accommodation.get(
                "currency",
                currency
            ),
        })

    # Do not assume a generic transport price covers the whole trip.
    transport_total = transport.get("total_price")

    price_scope = str(
        transport.get("price_scope", "")
    ).upper()

    if (
        transport_total is None
        and price_scope in {
            "TOTAL_TRIP",
            "ROUND_TRIP",
            "WHOLE_TRIP"
        }
    ):
        transport_total = transport.get("price")

    if transport_total is None:

        missing.append(
            "A provider-quoted transport price for the complete "
            "journey is unavailable or its price basis is unclear."
        )

    else:

        transport_description = (
            transport.get("name")
            or transport.get("airline")
            or transport.get("train_name")
            or transport.get("provider", "Transport")
        )

        expenses.append({
            "description": transport_description,
            "amount": transport_total,
            "currency": transport.get(
                "currency",
                currency
            ),
        })

    # If any required cost is missing, do not claim a complete total.
    if missing:

        return {
            "status": "UNKNOWN",
            "total_cost": None,
            "maximum_budget": (
                str(maximum_budget)
                if maximum_budget is not None
                else None
            ),
            "remaining_budget": None,
            "currency": currency.upper(),
            "known_quoted_expenses": expenses,
            "missing_information": missing,
            "note": (
                "Recommendations are not selections or bookings. "
                "No complete-trip total is claimed."
            ),
        }

    calculated = calculate_budget(
        expenses=expenses,
        maximum_budget=maximum_budget,
        currency=currency,
    )

    calculated["known_quoted_expenses"] = expenses
    calculated["missing_information"] = []

    calculated["note"] = (
        "Proposed scenario only; options are not user-confirmed "
        "bookings and other expenses may be excluded."
    )

    return calculated