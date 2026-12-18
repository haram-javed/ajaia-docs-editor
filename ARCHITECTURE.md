# Architecture and product decisions

## Product slice
A single-workspace document editor focused on the core lifecycle: create → edit → persist → import → share → reopen.

## System
- Browser: semantic HTML, CSS and vanilla JavaScript; `contenteditable` editor with a compact formatting toolbar.
- API: FastAPI JSON endpoints for users, documents and sharing; multipart endpoint for text imports.
- Persistence: SQLite stores users, documents and document-level share permissions.
- Access: owner or explicit share required for reads; only owners manage sharing; viewers are read-only; editors can update.

## Prioritization
1. Persistence and access rules first: these make the product meaningfully collaborative rather than a static mockup.
2. Document editing and import next: these are the main user workflows.
3. Responsive, low-friction interface and clear empty states.
4. Tests for the critical sharing boundary.

## Tradeoffs
The editor uses browser-native editing commands to avoid a large editor dependency inside a four-hour timebox. The demo uses seeded identities instead of production authentication. SQLite minimizes setup and is sufficient for a single-instance assessment demo. Production work would add real authentication, CSRF protection, stronger HTML policy, migrations, backups, rate limits, and concurrent-edit handling.
