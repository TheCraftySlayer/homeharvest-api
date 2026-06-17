import os
from typing import List, Optional, Union

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from homeharvest import scrape_property


app = FastAPI(
    title="HomeHarvest API",
    version="1.0.0",
    description="A small API wrapper around the HomeHarvest Python library."
)


class PropertySearchRequest(BaseModel):
    location: str = Field(..., example="Albuquerque, NM")
    listing_type: Optional[Union[str, List[str]]] = Field(
        default=None,
        example=["for_sale", "sold"]
    )
    property_type: Optional[List[str]] = None

    radius: Optional[float] = None
    mls_only: bool = False
    past_days: Optional[int] = None
    past_hours: Optional[int] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    updated_since: Optional[str] = None
    updated_in_past_hours: Optional[int] = None

    foreclosure: Optional[bool] = None
    extra_property_data: bool = False
    exclude_pending: bool = False

    beds_min: Optional[int] = None
    beds_max: Optional[int] = None
    baths_min: Optional[float] = None
    baths_max: Optional[float] = None
    sqft_min: Optional[int] = None
    sqft_max: Optional[int] = None
    price_min: Optional[int] = None
    price_max: Optional[int] = None
    lot_sqft_min: Optional[int] = None
    lot_sqft_max: Optional[int] = None
    year_built_min: Optional[int] = None
    year_built_max: Optional[int] = None

    sort_by: Optional[str] = None
    sort_direction: str = "desc"

    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    parallel: bool = True


@app.get("/")
def root():
    return {
        "name": "HomeHarvest API",
        "status": "ok",
        "docs": "/docs",
        "search_endpoint": "/properties/search"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/properties/search")
def search_properties(
    request: PropertySearchRequest,
    x_api_key: Optional[str] = Header(default=None)
):
    expected_key = os.getenv("HH_API_KEY")

    if expected_key and x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

    try:
        results = scrape_property(
            location=request.location,
            listing_type=request.listing_type,
            return_type="raw",
            property_type=request.property_type,
            radius=request.radius,
            mls_only=request.mls_only,
            past_days=request.past_days,
            past_hours=request.past_hours,
            date_from=request.date_from,
            date_to=request.date_to,
            updated_since=request.updated_since,
            updated_in_past_hours=request.updated_in_past_hours,
            foreclosure=request.foreclosure,
            extra_property_data=request.extra_property_data,
            exclude_pending=request.exclude_pending,
            beds_min=request.beds_min,
            beds_max=request.beds_max,
            baths_min=request.baths_min,
            baths_max=request.baths_max,
            sqft_min=request.sqft_min,
            sqft_max=request.sqft_max,
            price_min=request.price_min,
            price_max=request.price_max,
            lot_sqft_min=request.lot_sqft_min,
            lot_sqft_max=request.lot_sqft_max,
            year_built_min=request.year_built_min,
            year_built_max=request.year_built_max,
            sort_by=request.sort_by,
            sort_direction=request.sort_direction,
            limit=request.limit,
            offset=request.offset,
            parallel=request.parallel,
        )

        return {
            "count": len(results) if isinstance(results, list) else 0,
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
