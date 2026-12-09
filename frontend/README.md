# SkillSwap Frontend

> **Status:** Phase 1 Complete (Planning & Design). React + TypeScript + Vite scaffolding begins in **Phase 9 – Frontend Integration** (or Day 5 with OpenAPI mocks).

## Planned Architecture (`Phase 9+`)

```text
frontend/
├── src/
│   ├── api/            # Axios client (JWT interceptor + silent refresh) & OpenAPI-generated types
│   ├── components/     # Shared UI primitives (Button, Input, Modal, Toast, Skeleton, EmptyState)
│   ├── context/        # AuthContext, theme & layout state
│   ├── hooks/          # TanStack Query hooks per domain
│   ├── layouts/        # Desktop Sidebar + Mobile Bottom Navigation + ProtectedRoute
│   ├── pages/          # All 15 screens (13 MVP + 2 V2 placeholders)
│   └── main.tsx
├── index.html
├── package.json
├── tailwind.config.ts
├── tsconfig.json
└── vite.config.ts
```

See [docs/wireframes/README.md](../docs/wireframes/README.md) for all 15 screen specifications and responsive layouts (`375px`, `768px`, `1280px`).
