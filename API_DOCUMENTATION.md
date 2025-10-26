# Trading Dashboard API Documentation

Complete API reference for the Trading Dashboard backend.

## Base URL

```
http://localhost:8000
```

For production, replace with your actual domain.

## Authentication

Most endpoints require JWT authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

---

## Authentication Endpoints

### POST `/api/auth/login`

Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "username": "admin",
  "password": "password123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

**Errors:**
- `401 Unauthorized` - Invalid credentials
- `422 Unprocessable Entity` - Invalid request format

**Example:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password123"}'
```

---

### GET `/api/auth/me`

Get current authenticated user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "admin",
  "email": "admin@example.com",
  "avatar_url": "/uploads/avatars/image.jpg",
  "created_at": "2025-10-26T12:00:00",
  "updated_at": "2025-10-26T12:00:00"
}
```

**Errors:**
- `401 Unauthorized` - Invalid or expired token

**Example:**
```bash
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer <token>"
```

---

## User Endpoints

### PUT `/api/users/profile`

Update user profile information.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "username": "newusername",
  "email": "newemail@example.com"
}
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "newusername",
  "email": "newemail@example.com",
  "avatar_url": "/uploads/avatars/image.jpg",
  "created_at": "2025-10-26T12:00:00",
  "updated_at": "2025-10-26T14:30:00"
}
```

**Errors:**
- `400 Bad Request` - Username or email already exists
- `401 Unauthorized` - Invalid token
- `422 Unprocessable Entity` - Invalid data format

**Example:**
```bash
curl -X PUT http://localhost:8000/api/users/profile \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"username":"newname","email":"new@example.com"}'
```

---

### POST `/api/users/avatar`

Upload user avatar image.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Request Body:**
- Form field: `file` (image file)

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "admin",
  "email": "admin@example.com",
  "avatar_url": "/uploads/avatars/uuid.jpg",
  "created_at": "2025-10-26T12:00:00",
  "updated_at": "2025-10-26T14:30:00"
}
```

**Constraints:**
- Max file size: 5MB
- Allowed formats: .jpg, .jpeg, .png, .gif
- Image must be valid

**Errors:**
- `400 Bad Request` - Invalid file type or size
- `401 Unauthorized` - Invalid token

**Example:**
```bash
curl -X POST http://localhost:8000/api/users/avatar \
  -H "Authorization: Bearer <token>" \
  -F "file=@avatar.jpg"
```

---

### DELETE `/api/users/avatar`

Delete user avatar.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "admin",
  "email": "admin@example.com",
  "avatar_url": null,
  "created_at": "2025-10-26T12:00:00",
  "updated_at": "2025-10-26T14:45:00"
}
```

**Example:**
```bash
curl -X DELETE http://localhost:8000/api/users/avatar \
  -H "Authorization: Bearer <token>"
```

---

## Wallet Endpoints

### GET `/api/wallets`

Get all wallets for the current user.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
[
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "address": "0x1234567890123456789012345678901234567890",
    "nickname": "Main Trading Wallet",
    "created_at": "2025-10-26T12:00:00"
  },
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "address": "0x0987654321098765432109876543210987654321",
    "nickname": "Secondary Wallet",
    "created_at": "2025-10-26T13:00:00"
  }
]
```

**Example:**
```bash
curl http://localhost:8000/api/wallets \
  -H "Authorization: Bearer <token>"
```

---

### POST `/api/wallets`

Add a new wallet address.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "address": "0x1234567890123456789012345678901234567890",
  "nickname": "My Trading Wallet"
}
```

**Response:** `201 Created`
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "address": "0x1234567890123456789012345678901234567890",
  "nickname": "My Trading Wallet",
  "created_at": "2025-10-26T12:00:00"
}
```

**Validation:**
- Address must be valid Ethereum format (0x + 40 hex chars)
- Address must not already exist for this user

**Errors:**
- `400 Bad Request` - Invalid address or duplicate
- `401 Unauthorized` - Invalid token
- `422 Unprocessable Entity` - Invalid format

**Example:**
```bash
curl -X POST http://localhost:8000/api/wallets \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"address":"0x1234...","nickname":"Main Wallet"}'
```

---

### GET `/api/wallets/{wallet_id}`

Get a specific wallet by ID.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "address": "0x1234567890123456789012345678901234567890",
  "nickname": "Main Trading Wallet",
  "created_at": "2025-10-26T12:00:00"
}
```

**Errors:**
- `404 Not Found` - Wallet not found or doesn't belong to user

**Example:**
```bash
curl http://localhost:8000/api/wallets/660e8400-e29b-41d4-a716-446655440001 \
  -H "Authorization: Bearer <token>"
```

---

### PUT `/api/wallets/{wallet_id}`

Update a wallet (nickname only).

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "nickname": "Updated Wallet Name"
}
```

**Response:** `200 OK`
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "address": "0x1234567890123456789012345678901234567890",
  "nickname": "Updated Wallet Name",
  "created_at": "2025-10-26T12:00:00"
}
```

**Example:**
```bash
curl -X PUT http://localhost:8000/api/wallets/660e8400-e29b-41d4-a716-446655440001 \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"nickname":"New Name"}'
```

---

### DELETE `/api/wallets/{wallet_id}`

Delete a wallet.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

**Note:** This also clears all cached data for this wallet.

**Example:**
```bash
curl -X DELETE http://localhost:8000/api/wallets/660e8400-e29b-41d4-a716-446655440001 \
  -H "Authorization: Bearer <token>"
```

---

## Trading Data Endpoints

### GET `/api/trading/dashboard`

Get P&L summary for all wallets.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "wallets": [
    {
      "wallet_id": "660e8400-e29b-41d4-a716-446655440001",
      "address": "0x1234567890123456789012345678901234567890",
      "nickname": "Main Wallet",
      "account_value": "10000.50",
      "unrealized_pnl": "250.75",
      "realized_pnl_24h": "125.30",
      "total_positions": 3,
      "error": null
    }
  ],
  "total_account_value": "10000.50",
  "total_unrealized_pnl": "250.75",
  "total_realized_pnl_24h": "125.30",
  "last_updated": "2025-10-26T14:30:00"
}
```

**Caching:**
- Cached for 15 seconds
- Background task refreshes every 15 seconds

**Example:**
```bash
curl http://localhost:8000/api/trading/dashboard \
  -H "Authorization: Bearer <token>"
```

---

### GET `/api/trading/wallet/{wallet_id}`

Get detailed information for a specific wallet.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "wallet": {
    "wallet_id": "660e8400-e29b-41d4-a716-446655440001",
    "address": "0x1234567890123456789012345678901234567890",
    "nickname": "Main Wallet",
    "account_value": "10000.50",
    "unrealized_pnl": "250.75",
    "realized_pnl_24h": "125.30",
    "total_positions": 3,
    "error": null
  },
  "open_positions": [
    {
      "coin": "BTC",
      "szi": "0.5",
      "entry_px": "45000.00",
      "position_value": "22500.00",
      "unrealized_pnl": "500.00",
      "liquidation_px": "40000.00",
      "margin_used": "2250.00",
      "leverage": "10",
      "side": "long"
    }
  ],
  "recent_fills": [
    {
      "coin": "ETH",
      "px": "3000.00",
      "sz": "1.0",
      "side": "buy",
      "time": 1698345600000,
      "start_position": "0",
      "dir": "Open Long",
      "closed_pnl": "0",
      "hash": "0xabc...",
      "oid": 12345,
      "fee": "3.00",
      "tid": 67890,
      "crossed": false
    }
  ],
  "account_state": {
    "account_value": "10000.50",
    "total_margin_used": "3000.00",
    "total_ntl_pos": "7500.00",
    "total_raw_usd": "10000.50",
    "withdrawable": "7000.50"
  },
  "last_updated": "2025-10-26T14:30:00"
}
```

**Position Fields:**
- `coin`: Trading pair (e.g., "BTC", "ETH")
- `szi`: Position size (positive for long, negative for short)
- `entry_px`: Entry price
- `position_value`: Current position value in USD
- `unrealized_pnl`: Unrealized profit/loss
- `liquidation_px`: Liquidation price
- `margin_used`: Margin allocated to this position
- `leverage`: Leverage multiplier
- `side`: "long" or "short"

**Fill Fields:**
- `coin`: Trading pair
- `px`: Execution price
- `sz`: Fill size
- `side`: "buy" or "sell"
- `time`: Unix timestamp in milliseconds
- `closed_pnl`: Realized P&L from this fill
- `fee`: Trading fee paid
- `hash`: Transaction hash
- `oid`: Order ID
- `tid`: Trade ID

**Example:**
```bash
curl http://localhost:8000/api/trading/wallet/660e8400-e29b-41d4-a716-446655440001 \
  -H "Authorization: Bearer <token>"
```

---

## Health & Status Endpoints

### GET `/`

Root endpoint with API information.

**Response:** `200 OK`
```json
{
  "message": "Trading Dashboard API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

---

### GET `/health`

Health check endpoint.

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "redis": "connected"
}
```

**Response:** `503 Service Unavailable` (if unhealthy)
```json
{
  "status": "unhealthy",
  "error": "Redis connection failed"
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message here"
}
```

### Common HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `204 No Content` - Request successful, no content to return
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Authentication required or failed
- `403 Forbidden` - Access denied
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

---

## Rate Limiting

### Hyperliquid API Limits

- ~1200 requests per minute total
- Application implements automatic throttling
- 20 requests per minute per wallet (configurable)
- Exponential backoff on rate limit errors

### Application Caching

- Dashboard data: 15 seconds
- Wallet details: 15 seconds
- User state: 15 seconds
- User fills: 15 seconds
- Market meta: 15 seconds

---

## WebSocket Support

Currently, the API does not support WebSocket connections. Data is refreshed via polling every 15 seconds.

Future versions may include WebSocket support for real-time updates.

---

## Data Models

### User Model

```typescript
{
  id: string (UUID)
  username: string
  email?: string
  avatar_url?: string
  created_at: string (ISO 8601)
  updated_at: string (ISO 8601)
}
```

### Wallet Model

```typescript
{
  id: string (UUID)
  user_id: string (UUID)
  address: string (Ethereum address)
  nickname?: string
  created_at: string (ISO 8601)
}
```

### Position Model

```typescript
{
  coin: string
  szi: string (position size)
  entry_px?: string
  position_value?: string
  unrealized_pnl?: string
  liquidation_px?: string
  margin_used?: string
  leverage?: string
  side: "long" | "short"
}
```

### Fill Model

```typescript
{
  coin: string
  px: string (price)
  sz: string (size)
  side: "buy" | "sell"
  time: number (Unix timestamp ms)
  start_position: string
  dir: string
  closed_pnl: string
  hash: string
  oid: number
  fee: string
  tid: number
  crossed: boolean
}
```

---

## Interactive API Documentation

The backend provides interactive Swagger/OpenAPI documentation:

**URL:** http://localhost:8000/docs

Features:
- Try out endpoints directly from browser
- See request/response schemas
- Authentication support
- Automatic validation

---

## Example Integration

### Python Example

```python
import requests

BASE_URL = "http://localhost:8000"

# Login
response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "admin", "password": "password123"}
)
token = response.json()["access_token"]

# Get dashboard
headers = {"Authorization": f"Bearer {token}"}
dashboard = requests.get(
    f"{BASE_URL}/api/trading/dashboard",
    headers=headers
).json()

print(f"Total Account Value: ${dashboard['total_account_value']}")
```

### JavaScript/TypeScript Example

```typescript
const BASE_URL = 'http://localhost:8000';

// Login
const loginResponse = await fetch(`${BASE_URL}/api/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'admin',
    password: 'password123'
  })
});
const { access_token } = await loginResponse.json();

// Get dashboard
const dashboardResponse = await fetch(`${BASE_URL}/api/trading/dashboard`, {
  headers: { 'Authorization': `Bearer ${access_token}` }
});
const dashboard = await dashboardResponse.json();

console.log(`Total Account Value: $${dashboard.total_account_value}`);
```

---

## Security Best Practices

1. **Always use HTTPS in production**
2. **Store JWT tokens securely** (httpOnly cookies or secure storage)
3. **Implement token refresh** for long-lived sessions
4. **Validate all user inputs** on both client and server
5. **Use strong passwords** and implement password requirements
6. **Enable CORS** only for trusted origins
7. **Monitor rate limits** and implement proper error handling
8. **Keep SECRET_KEY secure** and rotate regularly

---

## Support

For API issues:
1. Check `/health` endpoint
2. Review backend logs
3. Verify authentication token
4. Check Hyperliquid API status
5. Consult interactive docs at `/docs`

---

Last Updated: October 26, 2025
API Version: 1.0.0

