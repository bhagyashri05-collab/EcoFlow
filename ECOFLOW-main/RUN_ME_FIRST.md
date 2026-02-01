# Run ECOFLOW with Docker

## Step 1: Start Docker Desktop

1. Open **Docker Desktop** from the Start menu.
2. Wait until it is **fully running** (whale icon in system tray, no "Docker Desktop is starting...").
3. If you see "Docker Desktop is running", you're good.

## Step 2: Run the project

**Option A – Double‑click (easiest)**  
- Double‑click **`run-ecoflow.bat`** in this folder.

**Option B – Command line**  
- Open **Command Prompt** or **PowerShell**.
- Run:
  ```bash
  cd "c:\Users\Vishal\Downloads\ECOFLOW-main\ECOFLOW-main"
  docker compose up -d
  ```

## Step 3: Open Odoo

1. Open: **http://localhost:8069**
2. **First time only:**
   - Create a new database (e.g. name: `ecoflow`, set a master password).
   - Go to **Apps** → **Update Apps List**.
   - Search **"EcoFlow"** → **Install**.

## Stop the project

```bash
cd "c:\Users\Vishal\Downloads\ECOFLOW-main\ECOFLOW-main"
docker compose down
```

## Troubleshooting

- **"permission denied" / "cannot connect to Docker"**  
  Docker Desktop is not running or not ready. Start it and wait until it says it’s running, then try again.

- **Port 8069 already in use**  
  Another app is using 8069. Stop it or change the port in `docker-compose.yml` (e.g. `"8070:8069"`).

- **Containers won’t start**  
  Run `docker compose up` (without `-d`) in the project folder and check the error messages.
