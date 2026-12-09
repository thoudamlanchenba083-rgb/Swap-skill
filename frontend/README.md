# SkillSwap Frontend

React + TypeScript + Vite SPA (Tailwind CSS, React Router, TanStack Query, Axios).

For full setup (backend, database, seed data, sign-in) see the [root README](../README.md#getting-started).

## Quick start

```bash
cp .env.example .env     # Windows: copy .env.example .env
npm install
npm run dev              # http://localhost:5173
```

`.env` must set `VITE_API_URL` (default `http://localhost:8000/api/v1`). Restart the dev server after changing it.

## Scripts

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the dev server |
| `npm run build` | Type-check and build for production |
| `npm run lint` | Run ESLint |
| `npm run preview` | Preview the production build |
