This folder contains start, stop, and rebuild scripts for Linux, macOS, and Windows:

- start-linux.sh / stop-linux.sh / rebuild-linux.sh
- start-mac.sh / stop-mac.sh / rebuild-mac.sh
- start-windows.bat / stop-windows.bat / rebuild-windows.bat

Startup scripts reuse existing Docker images by default. Linux/macOS startup tracks build-context changes and can prompt for rebuild when changes are detected. In non-interactive shells (for example Playwright web server startup), prompts auto-select their default choice.

Startup/rebuild scripts also wait for `/health` before reporting success so "container started" does not return early before FastAPI is actually ready.

Stop scripts default to `docker compose stop` (no teardown, no image removal). Optional flags:
- `--down`: run `docker compose down`
- `--remove-images`: run `docker compose down --rmi local`

All scripts assume execution from any location and resolve the project root relative to this directory.