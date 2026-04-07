# Flask Security Demo App

A small full-stack web application built with Flask, SQLite, HTML templates, and a polished UI. The app itself is secure, and the dashboard includes a safe presentation mode for explaining SQL injection and stored XSS.

## Project Objective

This project is meant to demonstrate two common web risks safely:

- SQL Injection in a login flow
- Stored XSS in a comment system

Instead of shipping exploitable code, the app includes two dashboard views:

- `Secure Mode`: shows the protections used in the real implementation
- `Demo Mode`: shows educational examples of unsafe patterns without enabling real attacks

## Features

- Login page with session-based authentication
- Dashboard shown after login
- Comment form with SQLite-backed comment storage
- Separate routes for login, dashboard, adding comments, and logout
- Clean folder structure using an application package
- Dashboard mode toggle for secure and demo presentation views
- Inline comparison panels for SQL injection and XSS concepts

## Project Structure

```text
.
|-- app.py
|-- init_db.py
|-- requirements.txt
|-- app/
|   |-- __init__.py
|   |-- db.py
|   |-- routes.py
|   |-- schema.sql
|   |-- static/
|   |   `-- css/
|   |       `-- style.css
|   `-- templates/
|       |-- base.html
|       |-- dashboard.html
|       `-- login.html
`-- instance/
```

## Setup

1. Create a virtual environment:

```powershell
python -m venv .venv
```

2. Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Initialize the database:

```powershell
python init_db.py
```

You can skip this step if you want. The app will create the database automatically on first run when `instance/portal.db` does not exist.

5. Start the app:

```powershell
python app.py
```

6. Open the site:

```text
http://127.0.0.1:5000
```

## Demo Login

- Username: `admin`
- Password: `password123`

## SQL Injection Attack

SQL injection happens when an application builds SQL by directly inserting untrusted input into the query string. An attacker may try to change the logic of the query instead of just supplying a normal username.

Sample attack-style input used in security training:

```text
' OR '1'='1
```

Unsafe pattern for explanation only:

```python
query = f"SELECT * FROM users WHERE username = '{username}'"
```

Secure pattern used in this app:

```python
query = "SELECT id, username, password_hash FROM users WHERE username = ?"
db.execute(query, (username,))
```

## XSS Attack

Stored XSS happens when user-provided content is saved and later rendered as active HTML or JavaScript in another user's browser.

Sample attack-style input used in security training:

```html
<script>alert('XSS')</script>
```

Unsafe pattern for explanation only:

```jinja2
{{ comment|safe }}
```

Secure pattern used in this app:

```jinja2
{{ comment }}
```

## Prevention Methods

- Use parameterized queries for database access
- Avoid raw string formatting for SQL statements
- Keep template autoescaping enabled
- Never mark untrusted user content as safe HTML
- Review any stored user input that is later displayed to other users

## Vulnerable vs Secure Comparison

- Vulnerable login code can let input reshape the SQL statement itself.
- Secure login code binds input as data, so the statement structure stays unchanged.
- Vulnerable comment rendering can execute attacker HTML or JavaScript.
- Secure comment rendering escapes the same content and shows it as text.

## Notes

- The app is intentionally kept non-exploitable.
- The SQLite database file is created in the `instance/portal.db` file.
