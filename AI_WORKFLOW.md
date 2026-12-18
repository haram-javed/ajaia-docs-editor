# AI workflow note

## Tools used
- ChatGPT: scope decomposition, architecture options, implementation scaffolding, test planning, README and submission drafting.
- Developer tools/browser: local execution, API and UX verification.

## Where AI accelerated work
AI helped turn the broad brief into a prioritized product slice, draft API contracts, scaffold the UI and backend, and identify access-control test cases.

## Human review and changes
The implementation deliberately avoids claiming production-grade authentication or real-time collaboration. The demo user selector is clearly labeled as a simulation. The scope favors persistent documents and enforceable owner/shared permissions over optional features.

## Verification plan
- Run the app locally and exercise create, edit, rename, refresh/reopen, import and share flows.
- Switch to a shared user and verify viewer/editor behavior.
- Run `pytest -q` and inspect failures before submission.
- Check responsive layout and browser console/network errors.

Only describe checks as completed after running them in the target environment.
