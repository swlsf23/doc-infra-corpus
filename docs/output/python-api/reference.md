# Python API (committed OpenAPI snapshot)

**Version:** `1.0.0`

Representative OpenAPI snapshot aligned with the illustrative FastAPI code in this folder.
This file is committed so documentation tooling does not need to import the app or install FastAPI.

## Overview

This page is generated from an OpenAPI description. Narrative text comes from each operation’s summary and description, from parameter and field descriptions, and from component schema descriptions—not from dumping the raw YAML/JSON spec.

## Endpoints

## `GET /health`

**Health check**

Returns a static payload indicating the service is reachable.

### Responses

| HTTP status | Meaning |
| --- | --- |
| `200` | Service is healthy. — Body `application/json`: schema [HealthStatus](#schema-healthstatus) |

## `GET /v1/items`

**List items**

Returns a collection of items. Supports optional pagination via limit and offset query parameters.

### Parameters

| Name | In | Required | Description |
| --- | --- | --- | --- |
| `limit` | query | no | Maximum number of items to return (default 50, max 100). |
| `offset` | query | no | Number of items to skip before returning results. |

### Responses

| HTTP status | Meaning |
| --- | --- |
| `200` | A page of items. — Body `application/json`: schema [ItemCollection](#schema-itemcollection) |
| `400` | The request was invalid or cannot be served. — Body `application/json`: schema [Error](#schema-error) |

## `POST /v1/items`

**Create item**

Creates a new item. The server assigns a unique identifier.

### Request body

**Request body** _(required)_

- **Media type:** `application/json`
  - **Schema:** [ItemCreate](#schema-itemcreate) (see Data models below).
  - **Example value:** `{"name": "Example item"}`

### Responses

| HTTP status | Meaning |
| --- | --- |
| `201` | Item created. — Body `application/json`: schema [Item](#schema-item) |
| `400` | The request was invalid or cannot be served. — Body `application/json`: schema [Error](#schema-error) |

## `GET /v1/items/{itemId}`

**Get item by id**

Returns a single item by its identifier.

### Parameters

| Name | In | Required | Description |
| --- | --- | --- | --- |
| `itemId` | path | yes | Unique identifier for an item. |

### Responses

| HTTP status | Meaning |
| --- | --- |
| `200` | Item found. — Body `application/json`: schema [Item](#schema-item) |
| `404` | The requested resource does not exist. — Body `application/json`: schema [Error](#schema-error) |

## `PATCH /v1/items/{itemId}`

**Update item**

Updates mutable fields on an existing item. Omitted fields are left unchanged.

### Parameters

| Name | In | Required | Description |
| --- | --- | --- | --- |
| `itemId` | path | yes | Unique identifier for an item. |

### Request body

**Request body** _(required)_

- **Media type:** `application/json`
  - **Schema:** [ItemUpdate](#schema-itemupdate) (see Data models below).
  - **Example value:** `{"name": "Renamed item"}`

### Responses

| HTTP status | Meaning |
| --- | --- |
| `200` | Updated item. — Body `application/json`: schema [Item](#schema-item) |
| `400` | The request was invalid or cannot be served. — Body `application/json`: schema [Error](#schema-error) |
| `404` | The requested resource does not exist. — Body `application/json`: schema [Error](#schema-error) |

## `DELETE /v1/items/{itemId}`

**Delete item**

Deletes an item by identifier. The response has no body on success.

### Parameters

| Name | In | Required | Description |
| --- | --- | --- | --- |
| `itemId` | path | yes | Unique identifier for an item. |

### Responses

| HTTP status | Meaning |
| --- | --- |
| `204` | Item deleted. |
| `404` | The requested resource does not exist. — Body `application/json`: schema [Error](#schema-error) |

## Data models

Structured request and response bodies use these models. Each table lists fields as they would appear in API documentation—not as raw JSON Schema.

<a id="schema-error"></a>
### Error

| Property | Type | Required | Description |
| --- | --- | --- | --- |
| `code` | string | yes | Machine-readable error code. |
| `message` | string | yes | Human-readable explanation suitable for logs or UI. |

<a id="schema-healthstatus"></a>
### HealthStatus

| Property | Type | Required | Description |
| --- | --- | --- | --- |
| `status` | string | yes | High-level health indicator. |

<a id="schema-item"></a>
### Item

| Property | Type | Required | Description |
| --- | --- | --- | --- |
| `createdAt` | string (date-time) | yes | Timestamp when the item was created (RFC 3339). |
| `id` | string (uuid) | yes | Unique identifier assigned by the server. |
| `name` | string | yes | Human-readable label for the item. |
| `updatedAt` | string (date-time) | yes | Timestamp when the item was last updated (RFC 3339). |

<a id="schema-itemcollection"></a>
### ItemCollection

| Property | Type | Required | Description |
| --- | --- | --- | --- |
| `items` | array of [Item](#schema-item) | yes | Items returned in this page. |
| `total` | integer | no | Total number of items matching the query (optional; may be omitted for large collections). |

<a id="schema-itemcreate"></a>
### ItemCreate

| Property | Type | Required | Description |
| --- | --- | --- | --- |
| `name` | string | yes | Initial name for the new item. |

<a id="schema-itemupdate"></a>
### ItemUpdate

| Property | Type | Required | Description |
| --- | --- | --- | --- |
| `name` | string | no | New name for the item. |
