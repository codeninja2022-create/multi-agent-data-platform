"""
Address enrichment tool — simulates an external enrichment service
(analogous to Syntelliread / Address Analyzer in a Sunrise pipeline).

In production: replace the mock with an authenticated HTTP call to the
real enrichment API endpoint, with retry logic and circuit-breaking.
"""
import json
import random
from langchain_core.tools import tool


def _mock_enrich(address: dict) -> dict:
    """Simulate enrichment API response for a single address."""
    return {
        **address,
        "standardized_address": address["raw_address"].title(),
        "latitude": round(35.5 + random.uniform(-0.5, 0.5), 6),
        "longitude": round(-78.6 + random.uniform(-0.5, 0.5), 6),
        "county": "Wake County",
        "congressional_district": f"NC-{random.randint(1, 14)}",
        "deliverability": random.choice(["DELIVERABLE", "DELIVERABLE", "UNDELIVERABLE"]),
        "enrichment_source": "MockEnrichmentAPI/v2",
        "confidence_score": round(random.uniform(0.85, 0.99), 3),
    }


@tool
def enrich_addresses(records_json: str) -> str:
    """
    Enrich a batch of address records via an external enrichment API.

    Accepts a JSON array of address records (as returned by query_address_records),
    appends geolocation, standardization, and deliverability fields,
    and returns the enriched batch.

    Args:
        records_json: JSON string — list of address dicts.

    Returns:
        JSON string of enriched address records.

    Production note:
        Replace _mock_enrich with:
            response = requests.post(
                SYNTELLIREAD_URL,
                json={"addresses": batch},
                headers={"Authorization": f"Bearer {API_KEY}"},
                timeout=30,
            )
    """
    records = json.loads(records_json)
    enriched = [_mock_enrich(r) for r in records]
    return json.dumps(enriched)


@tool
def calculate_enrichment_cost(unique_addresses: int, cost_per_call: float = 0.002) -> str:
    """
    Estimate API cost for enriching a given number of unique addresses.

    Useful for comparing deduplication strategies (e.g., DAG-side dedup
    vs preprocessing service) before committing to a design.

    Args:
        unique_addresses: Number of unique addresses needing enrichment.
        cost_per_call: Cost in USD per enrichment API call.

    Returns:
        JSON string with cost breakdown.
    """
    daily_cost = unique_addresses * cost_per_call
    monthly_cost = daily_cost * 30
    yearly_cost = daily_cost * 365
    return json.dumps({
        "unique_addresses_per_day": unique_addresses,
        "cost_per_call_usd": cost_per_call,
        "daily_cost_usd": round(daily_cost, 2),
        "monthly_cost_usd": round(monthly_cost, 2),
        "yearly_cost_usd": round(yearly_cost, 2),
    })
