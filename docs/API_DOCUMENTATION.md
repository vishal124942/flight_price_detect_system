# API Documentation

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Currently, the API does not require authentication. For production deployment, implement API key or JWT-based authentication.

## Endpoints

### Routes

#### Create Monitored Route

**Endpoint**: `POST /routes`

Creates a new flight route to monitor for price changes.

**Request Body**:
```json
{
  "origin": "NYC",
  "destination": "LON",
  "departure_date": "2025-12-15T00:00:00Z",
  "return_date": "2025-12-22T00:00:00Z",
  "cabin_class": "economy",
  "adults": 2,
  "children": 0,
  "infants": 0,
  "drop_threshold": 20.0
}
```

**Parameters**:
- `origin` (string, required): Origin airport IATA code (3 letters)
- `destination` (string, required): Destination airport IATA code (3 letters)
- `departure_date` (datetime, required): Departure date in ISO 8601 format
- `return_date` (datetime, optional): Return date for round trips
- `cabin_class` (string, default: "economy"): Cabin class (economy, business, first)
- `adults` (integer, default: 1): Number of adult passengers (1-9)
- `children` (integer, default: 0): Number of children (0-9)
- `infants` (integer, default: 0): Number of infants (0-9)
- `drop_threshold` (float, default: 15.0): Minimum price drop percentage to trigger alert (0-100)

**Response**: `201 Created`
```json
{
  "id": 1,
  "origin": "NYC",
  "destination": "LON",
  "departure_date": "2025-12-15T00:00:00Z",
  "return_date": "2025-12-22T00:00:00Z",
  "cabin_class": "economy",
  "adults": 2,
  "children": 0,
  "infants": 0,
  "drop_threshold": 20.0,
  "is_active": true,
  "created_at": "2025-11-05T17:00:00Z"
}
```

#### List Monitored Routes

**Endpoint**: `GET /routes`

Retrieves all monitored routes.

**Query Parameters**:
- `active_only` (boolean, default: true): Filter to only active routes

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "origin": "NYC",
    "destination": "LON",
    "departure_date": "2025-12-15T00:00:00Z",
    "return_date": "2025-12-22T00:00:00Z",
    "cabin_class": "economy",
    "adults": 2,
    "children": 0,
    "infants": 0,
    "drop_threshold": 20.0,
    "is_active": true,
    "created_at": "2025-11-05T17:00:00Z"
  }
]
```

#### Get Route Details

**Endpoint**: `GET /routes/{route_id}`

Retrieves details of a specific monitored route.

**Path Parameters**:
- `route_id` (integer): Route ID

**Response**: `200 OK`
```json
{
  "id": 1,
  "origin": "NYC",
  "destination": "LON",
  "departure_date": "2025-12-15T00:00:00Z",
  "return_date": "2025-12-22T00:00:00Z",
  "cabin_class": "economy",
  "adults": 2,
  "children": 0,
  "infants": 0,
  "drop_threshold": 20.0,
  "is_active": true,
  "created_at": "2025-11-05T17:00:00Z"
}
```

**Error Response**: `404 Not Found`
```json
{
  "detail": "Route not found"
}
```

#### Delete/Deactivate Route

**Endpoint**: `DELETE /routes/{route_id}`

Deactivates a monitored route (soft delete).

**Path Parameters**:
- `route_id` (integer): Route ID

**Response**: `204 No Content`

**Error Response**: `404 Not Found`

### Alerts

#### List Alerts

**Endpoint**: `GET /alerts`

Retrieves price alerts.

**Query Parameters**:
- `route_id` (integer, optional): Filter alerts by route ID
- `limit` (integer, default: 50): Maximum number of alerts to return

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "route_id": 1,
    "alert_type": "error_fare",
    "old_price": 650.0,
    "new_price": 350.0,
    "drop_percentage": 46.2,
    "currency": "USD",
    "airline": "BA",
    "booking_url": "https://booking-link.com",
    "message": "ERROR FARE DETECTED! NYC to LON for USD 350.00 (46.2% below average)",
    "channels_sent": ["telegram", "email", "webhook"],
    "is_sent": true,
    "created_at": "2025-11-05T18:00:00Z"
  }
]
```

#### Get Alert Details

**Endpoint**: `GET /alerts/{alert_id}`

Retrieves details of a specific alert.

**Path Parameters**:
- `alert_id` (integer): Alert ID

**Response**: `200 OK`
```json
{
  "id": 1,
  "route_id": 1,
  "alert_type": "error_fare",
  "old_price": 650.0,
  "new_price": 350.0,
  "drop_percentage": 46.2,
  "currency": "USD",
  "airline": "BA",
  "booking_url": "https://booking-link.com",
  "message": "ERROR FARE DETECTED! NYC to LON for USD 350.00 (46.2% below average)",
  "channels_sent": ["telegram", "email", "webhook"],
  "is_sent": true,
  "created_at": "2025-11-05T18:00:00Z"
}
```

**Error Response**: `404 Not Found`

### Health

#### Health Check

**Endpoint**: `GET /health`

Checks API health status.

**Response**: `200 OK`
```json
{
  "status": "healthy",
  "timestamp": "2025-11-05T17:00:00.000000"
}
```

## Alert Types

- `price_drop`: Significant price decrease based on configured threshold
- `error_fare`: Potential mistake fare (40-70% below historical average)

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Validation error message"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive Swagger/OpenAPI documentation where you can test all endpoints directly in your browser.

## Rate Limiting

Currently, no rate limiting is implemented. For production, consider implementing rate limiting based on IP or API key.

## Pagination

The `/alerts` endpoint supports basic limiting via the `limit` query parameter. For production, implement proper cursor-based pagination.

## Webhooks

When an alert is triggered and `WEBHOOK_URL` is configured, a POST request is sent with the alert payload:

```json
{
  "id": 123,
  "alert_type": "error_fare",
  "origin": "NYC",
  "destination": "LON",
  "departure_date": "2025-12-15",
  "return_date": "2025-12-22",
  "airline": "BA",
  "new_price": 350.00,
  "old_price": 650.00,
  "drop_percentage": 46.2,
  "currency": "USD",
  "booking_url": "https://booking-link.com"
}
```

Your webhook endpoint should respond with `200 OK` to acknowledge receipt.
