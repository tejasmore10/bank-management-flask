# Database

Created automatically by `init_db()` in `app.py` on start-up
(`CREATE ... IF NOT EXISTS`). Database name: `bank_management`.

```mermaid
erDiagram
    customers ||--o{ accounts : has
    accounts  ||--o{ transactions : records
    customers {
        int id PK
        varchar name
        varchar email
        varchar phone
    }
    accounts {
        int id PK
        int customer_id FK
        varchar account_type
        float balance
    }
    transactions {
        int id PK
        int account_id FK
        varchar type
        float amount
        timestamp date
    }
```

| Table | Column | Type | Notes |
|---|---|---|---|
| customers | id | INT AUTO_INCREMENT | primary key |
| customers | name | VARCHAR(100) | |
| customers | email | VARCHAR(100) | |
| customers | phone | VARCHAR(20) | |
| accounts | id | INT AUTO_INCREMENT | primary key |
| accounts | customer_id | INT | foreign key to `customers(id)` |
| accounts | account_type | VARCHAR(50) | |
| accounts | balance | FLOAT | |
| transactions | id | INT AUTO_INCREMENT | primary key |
| transactions | account_id | INT | foreign key to `accounts(id)` |
| transactions | type | VARCHAR(20) | `Deposit`, `Withdraw`, `Transfer Out`, `Transfer In` |
| transactions | amount | FLOAT | |
| transactions | date | TIMESTAMP | defaults to the current time |
