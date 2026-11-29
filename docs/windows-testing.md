# Test the emulator on Windows

## Start the local server

Install Python 3 and open PowerShell in the repository root. Install the dependencies and start the server with the local JSON database.

```powershell
python -m pip install -r requirements.txt
$env:RAYCITY_DB_ENGINE = 'json'
.\start_server.bat
```

Leave the server window open. By default, the server listens on HTTP port 80, login port 2180, and game port 2181. The JSON database is saved in `data/Raycity_db.json`.

## Install and open the client

The launcher expects a compatible local client at `RayCity/Raycity-local.exe`, configured to connect to `127.0.0.1`. The repository contains four client files. Place the full client in `RayCity/`, then keep or reapply the repository copies of these files after merging the client folders.

- `RayCity/Data/etc/string.jmd`
- `RayCity/DataSub/data09.0m`
- `RayCity/DataSub/data18.0m`
- `RayCity/Data/car/marugt.jmd`

From a second PowerShell window in the repository root, run `.\launch_game.bat`.

## Smoke test

1. Sign in, select or create a character, and enter the city.
2. Confirm that the starter car appears and can be driven.
3. Check the English text on the character screen and in the car shop. Some screens and labels still need translation.
4. Open the car and accessories shops. Vehicle listings, Maru GT rendering and purchase, and accessory purchases still need in-game verification.

If the client disconnects, check the server console for the last request or error before the disconnect. If the launcher cannot find the executable, verify the client path above.
