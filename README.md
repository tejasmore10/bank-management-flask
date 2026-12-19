# Bank Management System (Flask + MySQL)

A web-based bank management app built with Flask and MySQL. It stores customers, their accounts and a transaction history, and offers a JSON API for creating customers and accounts, depositing, withdrawing, transferring money and listing transactions.

> **Status:** the back end (`app.py`) is available in this repository. **The three HTML templates the page routes need were not part of the files provided, so the web pages are not included** (see [Missing files](#missing-files)). No screenshots or test results have been added yet. The app has not been run as part of preparing this repository.
>
> This is a learning / demo project. It has no login or authorisation and is **not suitable for real financial data**.

## Overview

```mermaid
flowchart LR
    B[Browser pages<br/>templates - missing] -->|fetch JSON| F[Flask app<br/>app.py]
    F -->|Flask-MySQLdb| M[(MySQL<br/>bank_management)]
```

On start-up `app.py` connects to MySQL, creates the `bank_management` database and the `customers`, `accounts` and `transactions` tables if they do not exist, and then serves the pages and the API.

## Features

- Add and list customers
- Create accounts of any type for a customer and list them with the customer's name
- Deposit and withdraw, with an insufficient-balance check on withdrawals
- Transfer between two accounts, with checks for same account, insufficient funds and unknown receiver
- Transaction history per account, newest first
- Automatic database and table creation on start-up
- Parameterised SQL queries (`%s` placeholders) for all user-supplied values

## Pages and API

Page routes (render templates from `templates/`):

| Route | Template |
|---|---|
| `/` | `customers.html` |
| `/accounts` | `accounts.html` |
| `/transactions` | `transactions.html` |

JSON API (full details in [`docs/api.md`](docs/api.md)):

| Method | Route | Purpose |
|---|---|---|
| GET, POST | `/api/customers` | List / add customers |
| GET, POST | `/api/accounts` | List / add accounts |
| POST | `/api/deposit` | Deposit into an account |
| POST | `/api/withdraw` | Withdraw from an account |
| POST | `/api/transfer` | Transfer between accounts |
| GET | `/api/transactions/<account_id>` | Transactions for one account |

The database layout is in [`docs/database.md`](docs/database.md).

## Requirements

- Python 3 (version used originally: **to confirm**)
- A running MySQL (or compatible) server
- Python packages in `requirements.txt`: `Flask`, `Flask-MySQLdb`, `mysqlclient` (versions used originally are not recorded, so none are pinned)
- `mysqlclient` compiles against the MySQL client library. On Debian/Ubuntu that usually means `sudo apt install python3-dev default-libmysqlclient-dev build-essential pkg-config` first; on Windows and macOS follow the [mysqlclient installation notes](https://github.com/PyMySQL/mysqlclient#install).

## Configuration

Connection details come from environment variables (nothing is stored in the repository):

| Variable | Default | Meaning |
|---|---|---|
| `MYSQL_HOST` | `localhost` | MySQL server host |
| `MYSQL_USER` | `root` | MySQL user (needs permission to create a database) |
| `MYSQL_PASSWORD` | empty | MySQL password |

The database name is fixed in the code as `bank_management`.

## Setup and run

```bash
git clone https://github.com/tejasmore10/bank-management-flask.git
cd bank-management-flask

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export MYSQL_USER=root             # Windows PowerShell: $env:MYSQL_USER="root"
export MYSQL_PASSWORD=your_password

python app.py
```

Flask starts in debug mode on `http://127.0.0.1:5000/`. The API can be tried without the HTML pages, for example:

```bash
curl -X POST http://127.0.0.1:5000/api/customers \
  -H "Content-Type: application/json" \
  -d '{"name": "Asha", "email": "asha@example.com", "phone": "9999999999"}'

curl http://127.0.0.1:5000/api/customers
```

(Examples are derived from the code and were not run when this README was written.)

## Missing files

`app.py` renders `customers.html`, `accounts.html` and `transactions.html`, but these files were not included in the project files provided, so `/`, `/accounts` and `/transactions` will fail with a "template not found" error until they are added to `templates/`. They were not recreated here because their design and behaviour are not known. If they exist in the original project folder, add them to `templates/` and any static files to `static/`.

## Repository structure

```
bank-management-flask/
├── app.py                # Flask application (originally "Bank Management.py")
├── requirements.txt
├── templates/            # HTML templates (missing - see above)
├── docs/
│   ├── api.md
│   └── database.md
├── .gitignore
├── LICENSE
└── README.md
```

## Notes on the code

Points noticed while documenting the code. The code has been left as originally written; these are open items for review and testing, not test results.

- **No authentication or authorisation** on any page or endpoint.
- **Amounts are not validated.** The code does not check that an amount is positive, so negative values would be accepted by deposit, withdraw and transfer and could change balances in the opposite direction.
- **Balances use `FLOAT`**, which can introduce rounding errors for money; `DECIMAL` is the usual choice.
- **Missing accounts:** `withdraw` reads `fetchone()[0]` without checking the account exists, and `deposit` does not check it either, so an unknown account ID would likely end in a server error rather than a clear message.
- **Transfers do not lock rows**, so two simultaneous requests on the same account could both pass the balance check.
- **Debug mode:** `app.run(debug=True)` enables Flask's debugger. It should not be exposed on a public network.
- The database and tables are created at import time, so the MySQL server must be reachable before the app starts.
- Request bodies are read with `request.get_json()` and accessed with `data['key']`, so a missing field would raise an error instead of returning a message.

## Screenshots

_To be added once the templates are available._

## License

Released under the [MIT License](LICENSE).

## Author

Maintained by [@tejasmore10](https://github.com/tejasmore10).
