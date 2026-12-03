# Noor Foods API

Run the API from `week-04/noor-foods-db/noor-foods-api`. Open
`http://127.0.0.1:8000/docs` for the generated OpenAPI reference.

## Endpoints

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/` | public | Service name and docs link |
| GET | `/health` | public | Health check |
| GET | `/categories` | public | List categories |
| GET | `/categories/{category_id}` | public | Read a category |
| GET | `/products` | public | Search/filter products; supports category, text, stock, price, limit, and offset |
| GET | `/products/low-stock?below=30` | public | Active products below the threshold with supplier contact details |
| GET | `/products/{product_id}` | public | Read product details, including attributes |
| POST | `/products` | staff bearer token | Create a product |
| PATCH | `/products/{product_id}` | staff bearer token | Update a product |
| DELETE | `/products/{product_id}` | staff bearer token | Delete a product |
| POST | `/products/{product_id}/deliveries` | staff bearer token | Record a stock delivery |
| GET | `/orders` | public | List orders with status/customer/city filters and pagination |
| GET | `/orders/{order_id}` | public | Read an order and its items |
| POST | `/customers/{customer_id}/orders` | staff bearer token | Place a stock-checked order transactionally |
| PATCH | `/orders/{order_id}` | staff bearer token | Update order status |
| POST | `/auth/register` | registration key | Provision a staff account; disabled if no key is configured |
| POST | `/auth/token` | public credentials | Exchange staff credentials for a bearer token |
| GET | `/auth/me` | staff bearer token | Read the current staff account |

`GET /products/low-stock` defaults to `below=30`; values below 1 return HTTP
422. The result is ordered by stock quantity and stable product ID. Conflicting
or impossible writes return explicit 409 responses; missing resources return
404; invalid or missing credentials return 401/403 as appropriate.

The browser CORS allow-list is environment-driven. It permits only the
configured origins and the methods/headers needed by the storefront. Do not
enable wildcard origins or remove staff authorization to make a frontend
request succeed.

## Test evidence

`pytest` runs API contract, product, authentication, order-transaction, and
LLM-unit tests against the separate test database. API route mutations remain
protected. The Week 5 UI's product search and detail views have also been
checked against the running API and local PostgreSQL data.
