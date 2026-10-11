# I2IT Publications client

The client uses Vite and requires Node.js 20.19+ or 22.12+.

## Development

Install dependencies and start the Vite development server:

```powershell
npm install
npm start
```

Open <http://localhost:5173>. Vite proxies `/api`, `/add`, `/edit`, and
`/delete` requests to the Flask server at `http://127.0.0.1:5000`.

Run the client tests with `npm test`, create a production build with
`npm run build`, and preview that build locally with `npm run preview`.
Production assets are written to `dist/`.

## Editor API security

The Flask server requires a bearer token for `/add`, `/edit`, and `/delete`.
Configure the token only in the server environment; never add it to the React
source, a `VITE_*` variable, or a checked-in file. For example, set these in
PowerShell before starting Flask:

```powershell
$env:RESEARCH_EDITOR_TOKEN = "<long-random-secret>"
$env:FRONTEND_ORIGINS = "http://localhost:5173"
```

If the token is missing or shorter than 32 characters, mutation requests fail
closed with HTTP 503. When an editor submits a change, the browser prompts for
the token and sends it in the `Authorization: Bearer` header; the client does
not store it. Use HTTPS when exposing the app outside local development. Set
`FRONTEND_ORIGINS` to the exact comma-separated frontend origins allowed to
make cross-origin requests.
