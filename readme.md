## Requirements

1. [Docker Desktop](https://www.docker.com/products/docker-desktop/) with Linux containers enabled
2. [Git](https://git-scm.com/downloads)
3. [Visual Studio Code](https://code.visualstudio.com/) or your preferred editor

Start Docker Desktop before running the application.

Node.js, Python, and application dependencies run inside Docker containers. You do not need to install them locally or create a Python virtual environment to run the project.

Verify Docker is available:

```powershell
docker --version
docker compose version
```

## Installation

### 1. Clone the Repository

```powershell
git clone https://github.com/phtawde/NexusLocker.git
cd NexusLocker
```

Open the project in VS Code:

```powershell
code .
```

### 2. Configure Environment Variables

Create a `.env` file in the project root, alongside `compose.yaml`.

If an `.env.example` file is provided, copy it:

```powershell
Copy-Item .env.example .env
```

Configure the variables used by Compose:

```dotenv
FLASK_SECRET_KEY=replace-with-a-long-random-secret
DEV_SEED_PASSWORD=choose-a-local-test-password
INTERNAL_API_TOKEN=replace-with-another-long-random-secret
```

Do not commit `.env` to Git. Commit `.env.example` with placeholder values instead.

### 3. Build the Containers

From the project root:

```powershell
docker compose build
```

Each backend service installs its own Python dependencies. The frontend installs its Node.js dependencies inside Docker.

### 4. Initialize the Databases

Run each service's initialization script:

```powershell
docker compose run --rm --no-deps accounts python database/seed.py
docker compose run --rm --no-deps catalog python database/seed.py
docker compose run --rm --no-deps orders python database/seed.py
```

The accounts script creates development users. The catalog script imports products from:

```text
services/catalog/database/products.json
```

The orders script initializes its database tables.

These commands can run without the API containers already running. The catalog seed script is intended for an empty products table and refuses a repeated import into a populated table.

## Application Startup

Run commands from the project root.

### Start the Current Development Services

```powershell
docker compose up --build frontend accounts catalog
```

This starts:

| Service | Purpose |
|---|---|
| `frontend` | React frontend through Vite |
| `accounts` | Registration, login, and sessions |
| `catalog` | Products, searching, and inventory reservations |

Open:

```text
http://localhost:5173
```

The frontend service must publish port `5173` in `compose.yaml`:

```yaml
ports:
  - "127.0.0.1:5173:5173"
```

Vite forwards API requests to the backend containers:

| Request | Destination |
|---|---|
| `/api/auth/*` | `http://accounts:8000` |
| `/api/products` and its subroutes | `http://catalog:8000` |

These container addresses belong in `vite.config.js`. Browser-side requests should use relative paths such as `/api/products`.

### Run in the Background

```powershell
docker compose up -d --build frontend accounts catalog
```

View logs:

```powershell
docker compose logs -f frontend accounts catalog
```

View container status:

```powershell
docker compose ps -a
```

### Start Additional Services

Once the orders service is implemented and configured:

```powershell
docker compose up -d orders
```

To start every service defined in Compose:

```powershell
docker compose up -d --build
```

Only start the gateway once its configured upstream services are available. If using the development gateway configuration and its port mapping, access the application at:

```text
http://localhost:8080
```

### Stop the Application

If running in the foreground, press `Ctrl+C`.

To stop the project's containers and remove their network:

```powershell
docker compose down
```

Named volumes preserve the databases and frontend dependencies.

**Do not add `--volumes` or `-v` unless you intend to delete the project's persistent volumes, including its databases.**

## Development Workflow

Edit source files locally in VS Code. Compose mounts the source folders into the containers:

- Vite reloads frontend changes.
- Flask reloads backend Python changes.
- Python bytecode generation is disabled by the backend Dockerfiles.
- Frontend `node_modules` is stored in a Docker volume.
- Each service's database is stored in its own persistent Docker volume.

You do not need to rebuild for ordinary source-code changes.

After changing a backend's `requirements.txt` or Dockerfile, rebuild that service:

```powershell
docker compose up -d --build catalog
```

Replace `catalog` with the service you changed.

After changing environment variables or port mappings in Compose, recreate the affected service:

```powershell
docker compose up -d accounts
```

### Naming Conventions
Follow the naming convention scheme below.

| Item | Convention | Example |
|---|---|---|
| Python files and modules | snake_case | `product_service.py` |
| Classes | PascalCase | `Product`, `ProductNotFoundError` |
| Python functions and methods | camelCase | `getById()`, `getProductDetails()` |
| Python variables and parameters | camelCase | `productId`, `catalogKey` |
| Internal helpers | Leading underscore + camelCase | `_getDetails()`, `_makeProduct()` |
| Constants | UPPER_SNAKE_CASE | `_DETAIL_FIELDS`, `DATABASE_PATH` |
| Database columns and MongoDB fields | snake_case | `product_id`, `catalog_key` |
| API JSON fields | snake_case | `"product_id"`, `"source_paths"` |
| Flask route-handler functions | snake_case | `get_product()` |
| React components | PascalCase | `ProductViewer` |
| JavaScript functions and variables | camelCase | `selectedVariant`, `addToCart()` |

### Frontend Dependencies

Install a frontend package inside the running container:

```powershell
docker compose exec frontend npm install package-name
```

Commit the resulting changes to `frontend/package.json` and `frontend/package-lock.json`.

After pulling changes that update the frontend lockfile, synchronize the dependency volume:

```powershell
docker compose exec frontend npm ci
docker compose restart frontend
```

### Backend Dependencies

Add dependencies to the appropriate service's `requirements.txt`, then rebuild that service.

Dependencies are separate for accounts, catalog, and orders.

## Understanding Project Files

```text
NexusLocker/
    compose.yaml
    .env.example
    .gitignore

    frontend/
        Dockerfile
        .dockerignore
        package.json
        package-lock.json
        eslint.config.js
        vite.config.js
        src/
        public/

    services/
        accounts/
            Dockerfile
            .dockerignore
            requirements.txt
            backend/
            database/

        catalog/
            Dockerfile
            .dockerignore
            requirements.txt
            backend/
            database/
                schema.sql
                seed.py
                products.json

        orders/
            Dockerfile
            .dockerignore
            requirements.txt
            backend/
            database/

    gateway/
        nginx.conf
```

| File | Purpose |
|---|---|
| `compose.yaml` | Defines containers, environment variables, networks, ports, and volumes |
| `Dockerfile` | Defines how to build a container image |
| `.dockerignore` | Excludes files from a Docker build |
| `requirements.txt` | Lists a backend service's Python dependencies |
| `package.json` | Defines frontend scripts and dependencies |
| `package-lock.json` | Records exact frontend dependency versions |
| `eslint.config.js` | Defines JavaScript linting rules |
| `vite.config.js` | Configures the frontend development server and API proxies |
| `gateway/nginx.conf` | Routes requests through the Nginx gateway |
| `schema.sql` | Defines a service's database tables |
| `seed.py` | Initializes tables and development data |

Commit configuration files and dependency lockfiles. Exclude secrets, generated dependencies, caches, and database files.

### Hiding Generated Files in VS Code

Optionally create `.vscode/settings.json`:

```json
{
  "files.exclude": {
    "**/node_modules": true,
    "**/__pycache__": true,
    "**/.pytest_cache": true,
    "**/dist": true,
    "**/.venv": true
  }
}
```

Keep configuration files visible while working on the Docker environment.

## Architecture

The backend is being separated into three services:

| Service | Responsibility |
|---|---|
| Accounts | Users, authentication, and session validation |
| Catalog | Products, prices, inventory, and reservations |
| Orders | Carts, checkout coordination, and order history |

Each service accesses its own database. Communication between services uses HTTP clients rather than direct imports or shared database access.

Checkout does not process payments.

## Diagrams

Review the diagrams against the current implementation. Older diagrams may still show the previous single-backend architecture.

### Architecture — Previous Design

<img width="2212" height="897" alt="Previous Architecture Diagram" src="https://github.com/user-attachments/assets/b94d7cd1-a40f-447c-b66a-6fb095d1e2fa" />

### Classes

<img width="822" height="1057" alt="Class Diagram" src="https://github.com/user-attachments/assets/79137925-ca6e-4dff-a3ec-f3695c59631b" />

### State Chart — Cart

<img width="767" height="76" alt="Cart State Chart" src="https://github.com/user-attachments/assets/6e8011b6-f893-415a-a2b8-dba3c7860873" />

### Sequence — Checkout

<img width="727" height="374" alt="Checkout Sequence Diagram" src="https://github.com/user-attachments/assets/8f4c996d-b4d7-4219-8bc6-90834552e08c" />

### Use Case

<img width="403" height="912" alt="Use Case Diagram" src="https://github.com/user-attachments/assets/43b9885b-afbe-4c59-ad8d-87c5f4ccf1f2" />
