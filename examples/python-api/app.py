"""
Generic items REST API (FastAPI) — **corpus / illustrative** code.

Where the API reference text comes from in this Python pillar
--------------------------------------------------------------
1. **Module and class docstrings** (this block and each ``class`` below) — shown in Sphinx/pdoc
   style tools; they are the plain-English explanation for maintainers reading source.
2. **FastAPI route arguments** — ``summary=`` and ``description=`` on each ``@app.get/post/...``
   become the operation summary and long description in OpenAPI.
3. **Pydantic ``Field(description=...)``** — each field’s text becomes the property description in
   the generated OpenAPI ``components.schemas`` section.
4. **``examples/python-api/openapi.snapshot.yaml``** — checked-in mirror of the contract for static
   doc pipelines that should not import FastAPI.

The script ``scripts/openapi_to_markdown.py`` turns OpenAPI *descriptions* into readable Markdown
under ``docs/output/``; it does not treat your source file as the input format.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(
    title="Generic Items API",
    version="1.0.0",
    description=(
        "Small JSON REST API for generic `items` resources. "
        "This OpenAPI document is generated from code (routes and Pydantic models)."
    ),
)


class HealthStatus(BaseModel):
    """Service health indicator."""

    status: str = Field(description="High-level health indicator.", examples=["ok"])


class Error(BaseModel):
    """Standard error payload."""

    code: str = Field(description="Machine-readable error code.")
    message: str = Field(description="Human-readable explanation suitable for logs or UI.")


class Item(BaseModel):
    """A stored item with server-assigned timestamps."""

    id: str = Field(description="Unique identifier assigned by the server.")
    name: str = Field(description="Human-readable label for the item.", min_length=1, max_length=200)
    createdAt: str = Field(description="Timestamp when the item was created (RFC 3339).")
    updatedAt: str = Field(description="Timestamp when the item was last updated (RFC 3339).")


class ItemCreate(BaseModel):
    """Payload for creating an item."""

    name: str = Field(description="Initial name for the new item.", min_length=1, max_length=200)


class ItemUpdate(BaseModel):
    """Payload for partially updating an item."""

    name: str | None = Field(
        default=None,
        description="New name for the item.",
        min_length=1,
        max_length=200,
    )


class ItemCollection(BaseModel):
    """Paginated collection response."""

    items: list[Item] = Field(description="Items returned in this page.")
    total: int | None = Field(
        default=None,
        description="Total number of items matching the query (optional).",
        ge=0,
    )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


# In-memory backing store for the sample only — not documented as part of the public contract.
_STORE: dict[str, dict] = {}


# ---------------------------------------------------------------------------
# Health
# Reference text: route ``summary`` / ``description`` below + ``HealthStatus`` field descriptions.
# ---------------------------------------------------------------------------
@app.get(
    "/health",
    response_model=HealthStatus,
    tags=["Health"],
    summary="Health check",
    description="Returns a static payload indicating the service is reachable.",
)
def get_health() -> HealthStatus:
    return HealthStatus(status="ok")


# ---------------------------------------------------------------------------
# Items — collection
# ---------------------------------------------------------------------------
@app.get(
    "/v1/items",
    response_model=ItemCollection,
    tags=["Items"],
    summary="List items",
    description="Returns a collection of items with optional pagination via limit and offset.",
)
def list_items(
    limit: Annotated[int, Query(ge=1, le=100, description="Maximum items to return.")] = 50,
    offset: Annotated[int, Query(ge=0, description="Number of items to skip.")] = 0,
) -> ItemCollection:
    rows = list(_STORE.values())
    rows.sort(key=lambda r: r["createdAt"])
    total = len(rows)
    page = rows[offset : offset + limit]
    return ItemCollection(items=[Item.model_validate(r) for r in page], total=total)


# ---------------------------------------------------------------------------
# Items — create (reference: route docstring + ``ItemCreate`` field descriptions)
# ---------------------------------------------------------------------------
@app.post(
    "/v1/items",
    response_model=Item,
    status_code=status.HTTP_201_CREATED,
    tags=["Items"],
    summary="Create item",
    description="Creates a new item. The server assigns a unique identifier and timestamps.",
    responses={400: {"model": Error, "description": "Invalid request body."}},
)
def create_item(body: ItemCreate) -> JSONResponse:
    iid = str(uuid.uuid4())
    ts = _now()
    row = {"id": iid, "name": body.name, "createdAt": ts, "updatedAt": ts}
    _STORE[iid] = row
    payload = Item.model_validate(row)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=payload.model_dump(),
        headers={"Location": f"/v1/items/{iid}"},
    )


# ---------------------------------------------------------------------------
# Items — read one / update / delete
# ---------------------------------------------------------------------------
@app.get(
    "/v1/items/{item_id}",
    response_model=Item,
    tags=["Items"],
    summary="Get item by id",
    description="Returns a single item by its identifier.",
    responses={404: {"model": Error, "description": "Item not found."}},
)
def get_item(item_id: str) -> Item:
    row = _STORE.get(item_id)
    if not row:
        raise HTTPException(status_code=404, detail={"code": "not_found", "message": "Item not found."})
    return Item.model_validate(row)


@app.patch(
    "/v1/items/{item_id}",
    response_model=Item,
    tags=["Items"],
    summary="Update item",
    description="Updates mutable fields on an existing item. Omitted fields are left unchanged.",
    responses={
        400: {"model": Error, "description": "Invalid request body."},
        404: {"model": Error, "description": "Item not found."},
    },
)
def update_item(item_id: str, body: ItemUpdate) -> Item:
    row = _STORE.get(item_id)
    if not row:
        raise HTTPException(status_code=404, detail={"code": "not_found", "message": "Item not found."})
    if body.name is None:
        return Item.model_validate(row)
    row = {**row, "name": body.name, "updatedAt": _now()}
    _STORE[item_id] = row
    return Item.model_validate(row)


@app.delete(
    "/v1/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Items"],
    summary="Delete item",
    description="Deletes an item by identifier. The response has no body on success.",
    responses={404: {"model": Error, "description": "Item not found."}},
)
def delete_item(item_id: str) -> None:
    if item_id not in _STORE:
        raise HTTPException(status_code=404, detail={"code": "not_found", "message": "Item not found."})
    del _STORE[item_id]
    return None
