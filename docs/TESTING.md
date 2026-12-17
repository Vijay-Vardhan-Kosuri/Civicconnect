# Testing Guide

## Backend (Pytest + Pytest-Django)
- Test suite lives in `backend/tests/` organized by app (`accounts`, `locations`, `departments`, `citizens`, `complaints`, `assignments`, `field_operations`, `documents`, `notifications`, `escalation`, `feedback`, `analytics`, `audit`, `integration`, `core`).
- Run all backend tests:
  ```bash
  cd backend
  pytest
  ```
- Run with coverage:
  ```bash
  pytest --cov=apps --cov-report=term-missing
  ```

## Frontend (Vitest + React Testing Library)
- Unit and integration tests live in `frontend/tests/unit/` and `frontend/tests/integration/`.
- Run frontend tests:
  ```bash
  cd frontend
  npm test
  ```

## End-to-End (Playwright)
- E2E tests live in `frontend/tests/e2e/`.
- Run E2E tests against running servers:
  ```bash
  cd frontend
  npm run test:e2e
  ```
