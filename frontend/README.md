# Parlo frontend

The frontend uses one shared API client in `shared/api/client.js`. The REST base URL must include `/api/v1` and is configured independently for each app.

## Web

```powershell
cd frontend/web
npm install
Copy-Item .env.example .env.local
# Edit VITE_API_BASE_URL if the API is not at the local default.
npm run dev
```

Run `npm run lint` and `npm run build` from `frontend/web`.

## Mobile

```powershell
cd frontend/mobile
npm install
Copy-Item .env.example .env
# Set EXPO_PUBLIC_API_BASE_URL to an address reachable from the phone.
npm start
```

On a physical phone, `localhost` and `127.0.0.1` point to the phone itself. Use the approved HTTPS environment, or an approved LAN address for a local pilot, and configure the matching web origin in backend `CORS_ORIGINS`. Expo public variables are bundled into the app; only put the API URL and non-secret mock toggle there.

## API and mode settings

- Web: `VITE_API_BASE_URL` (default `http://127.0.0.1:8000/api/v1`) and optional `VITE_USE_MOCK=true` for development.
- Mobile: `EXPO_PUBLIC_API_BASE_URL` (must be reachable by device) and optional `EXPO_PUBLIC_USE_MOCK=true`.
- Both mock toggles default off. No AI provider key belongs in either frontend.
- Interface locale is persisted separately from the FR/EN practice language sent to the API.

Backend environment setup, commands and the live-provider limitations are documented in `../Projet9_Backend_Final_Pour_Omar_2026-12-11/BACKEND_FINAL/backend/README.md` and the integration handoff at `../Projet9_Backend_Final_Pour_Omar_2026-12-11/INTEGRATION_OMAR.md`.
