# API reference

Derived from `app.py`. All request and response bodies are JSON. Behaviour has
not been tested; error handling is as written in the code.

## Customers

`GET /api/customers` - returns a list:

```json
[{"id": 1, "name": "Asha", "email": "asha@example.com", "phone": "9999999999"}]
```

`POST /api/customers`

```json
{"name": "Asha", "email": "asha@example.com", "phone": "9999999999"}
```
Response: `{"message": "Customer added successfully"}`

## Accounts

`GET /api/accounts` - accounts joined with the customer's name:

```json
[{"id": 1, "customer_name": "Asha", "account_type": "Savings", "balance": 1000.0}]
```

`POST /api/accounts`

```json
{"customer_id": 1, "account_type": "Savings", "balance": 1000}
```
Response: `{"message": "Account added successfully"}`

## Deposit

`POST /api/deposit`

```json
{"account_id": 1, "amount": 500}
```
Response: `{"message": "Deposit successful"}`. Adds a `Deposit` transaction.

## Withdraw

`POST /api/withdraw`

```json
{"account_id": 1, "amount": 200}
```
Responses: `{"message": "Withdraw successful"}`, or HTTP 400 `{"message": "Insufficient balance"}`. Adds a `Withdraw` transaction.

## Transfer

`POST /api/transfer`

```json
{"from_account": 1, "to_account": 2, "amount": 300}
```

| Result | HTTP | Message |
|---|---|---|
| Success | 200 | `Transfer successful` |
| Same account | 400 | `Cannot transfer to the same account` |
| Sender missing or balance too low | 400 | `Insufficient funds` |
| Receiver missing | 400 | `Receiver account not found` |

A successful transfer adds a `Transfer Out` transaction for the sender and a `Transfer In` transaction for the receiver.

## Transactions

`GET /api/transactions/<account_id>` - newest first:

```json
[{"id": 3, "account_id": 1, "type": "Deposit", "amount": 500.0, "date": "2026-01-01 10:00:00"}]
```

Transaction `type` values used by the code: `Deposit`, `Withdraw`, `Transfer Out`, `Transfer In`.
