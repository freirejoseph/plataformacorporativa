# Plataforma Corporativa

Landing portal for the platform.

## Purpose
This portal is the authenticated user entry point for the platform. It reads the
current HttpOnly session, renders only portals returned by the backend and asks
the server for authorization before opening a destination.

## What you can preview here
- dynamic authorized portal cards
- session-driven user, role and group context
- server-side portal opening authorization
- SECURITY-AI integration modes `disabled`, `shadow` and `enforced`
- explicit unauthenticated state with no protected data

## Files
- `index.html`
- `styles.css`
- `app.js`

## Preview
Open the portal through the backend so `/api` and the session cookies share the
same origin:

```powershell
py -3.12 apps\accesos-menues\backend\main.py
```

Then open `http://127.0.0.1:8000/`.
