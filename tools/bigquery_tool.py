"""
Data tools — BigQuery query interface.

In production: swap the mock implementation for
google.cloud.bigquery.Client calls. The tool signature stays identical,
so the agent graph doesn't need to change.
"""
import json
import random
from langchain_core.tools import tool

# ---------------------------------------------------------------------------
# Simulated address records (stand-in for a BigQuery query result)
# ---------------------------------------------------------------------------
_MOCK_ADDRESS_RECORDS = [
    {"id": i, "raw_address": addr, "city": city, "state": st, "zip": zip_}
    for i, (addr, city, st, zip_) in enumerate([
        ("123 Main St", "Raleigh", "NC", "27601"),
        ("456 Oak Ave", "Durham", "NC", "27701"),
        ("789 Pine Rd", "Chapel Hill", "NC", "27514"),
        ("101 Elm Blvd", "Cary", "NC", "27511"),
        ("202 Maple Dr", "Apex", "NC", "27502"),
        ("303 Cedar Ln", "Fuquay-Varina", "NC", "27526"),
        ("404 Birch St", "Holly Springs", "NC", "27540"),
        ("505 Walnut Way", "Morrisville", "NC", "27560"),
    ], start=1)
]


@tool
def query_address_records(limit: int = 10, state_filter: str = "") -> str:
    """
    Query address records from BigQuery (mocked).

    Args:
        limit: Maximum number of records to return.
        state_filter: Optional 2-letter state code to filter by (e.g. 'NC').

    Returns:
        JSON string of address records.

    Production note:
        Replace the mock with:
            client = bigquery.Client()
            query = f"SELECT * FROM `project.dataset.addresses` LIMIT {limit}"
            rows = client.query(query).result()
    """
    records = _MOCK_ADDRESS_RECORDS
    if state_filter:
        records = [r for r in records if r["state"] == state_filter.upper()]
    return json.dumps(records[:limit])


@tool
def get_deduplication_stats(table: str = "Address_History") -> str:
    """
    Return deduplication statistics for an address table.

    Mirrors the Address_History dedup pattern used in production pipelines:
    total records vs unique addresses needing enrichment.

    Args:
        table: BigQuery table name to analyse.

    Returns:
        JSON string with deduplication stats.
    """
    total = random.randint(2_800_000, 3_200_000)
    unique = random.randint(45_000, 55_000)
    duplicate_rate = round((1 - unique / total) * 100, 2)
    return json.dumps({
        "table": table,
        "total_records": total,
        "unique_addresses": unique,
        "duplicate_records": total - unique,
        "duplicate_rate_pct": duplicate_rate,
        "estimated_api_savings": f"{total - unique:,} unnecessary API calls avoided",
    })
