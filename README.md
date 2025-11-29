# ClarifAI — Monorepo Overview

This workspace contains three related components for an agentic misinformation research/demo stack: a React Native demo app, a native Android overlay module, and a FastAPI backend. The purpose of this top-level README is to summarize the contents, point to the component READMEs, and provide quickstart and development notes so you (or other contributors) can get up and running quickly.

**Projects included**
- `cuddly-goggles/`: A React Native front-end (app) that demonstrates capturing and analyzing screenshots, UI for analysis results, and RN-side integration with the overlay native module. See `cuddly-goggles/README` (there is no dedicated README file inside, but relevant project files live under `cuddly-goggles/src/`).
- `fluffy-parakeet/`: Native Android module that implements a persistent overlay and single-frame screen capture using MediaProjection. See `fluffy-parakeet/README_ANDROID_MODULE.md` for integration and Play Store considerations.
- `glowing-journey/`: FastAPI backend implementing the Agentic Misinformation Platform — OCR, LLM orchestration, evidence retrieval, and persistence. See `glowing-journey/README.md` for detailed backend quickstart and architecture.

**How these pieces fit together**
- `fluffy-parakeet` provides the Android overlay and capture capability used by `cuddly-goggles` when running on Android devices. It emits capture events and a base64 PNG payload consumed by the RN app.
- `cuddly-goggles` is the demo client that triggers captures, displays analysis progress and results, and can send screenshots (or URLs) to the backend for deeper analysis.
- `glowing-journey` is the analysis backend: it accepts screenshots/URLs, runs OCR and multi-stage LLM analysis, stores results, and provides APIs consumed by the RN app.

**Quickstart (local, high-level)**
Prerequisites: Node.js (14+), Yarn or npm, Python 3.11, Docker (optional for services), Android SDK for the native module.

### 1. Full App Setup (Automated)
We have provided scripts and configuration to connect the pieces easily.

**Step A: Backend**
Start the entire backend stack (API, DB, Redis, Worker) using Docker Compose from the root:
```bash
docker compose up --build
```
The API will be available at `http://localhost:8000`.

**Step B: Android App Integration**
The `cuddly-goggles` project requires the Android native module from `fluffy-parakeet`.
1. Ensure you have generated the Android project in `cuddly-goggles` (if not already present):
   ```bash
   cd cuddly-goggles
   # If android/ folder is missing:
   npx react-native upgrade
   ```
2. Run the integration script from the root:
   ```bash
   ./setup_full_app.sh
   ```
3. Follow the **Manual Steps** printed by the script (editing `AndroidManifest.xml` and `MainApplication.kt`).

**Step C: Run the App**
```bash
cd cuddly-goggles
yarn install
yarn android
```
The app is pre-configured to connect to `http://10.0.2.2:8000` (Android emulator's localhost) to talk to the backend.

---

**Manual Setup (if not using scripts)**

- Start the backend (recommended via virtualenv or Docker):
  - Copy `.env.example` to `.env` inside `glowing-journey/` and configure secrets.
  - Install deps and run migrations:
    - `cd glowing-journey && pip install -e . && alembic upgrade head`
  - Start services (postgres/redis/chroma) via Docker Compose if desired:
    - `docker compose up -d`
  - Run the API:
    - `uvicorn app.main:app --reload`

- Run the React Native app (`cuddly-goggles`):
  - `cd cuddly-goggles`
  - `yarn install` (or `npm install`)
  - Start Metro: `yarn start`
  - Run on device/emulator following your usual RN workflow (`yarn android` / `yarn ios`).

- Build/use the native overlay (`fluffy-parakeet`):
  - The `fluffy-parakeet/README_ANDROID_MODULE.md` contains detailed integration steps for adding the module sources to an Android app, Gradle snippets, permissions, and privacy notes.

**Developer notes & tips**
- Use the backend's `glowing-journey/README.md` for database, Celery, and OCR configuration details. It contains commands to run tests and the dev stack.
- When integrating the Android overlay into the RN app, confirm package names and permissions (overlay permission + MediaProjection consent). See `fluffy-parakeet/README_ANDROID_MODULE.md`.
- The RN app already includes a JS wrapper under `cuddly-goggles/src/native/OverlayModule.ts` for event listening and capture calls.

**Files of interest**
- `cuddly-goggles/src/` — RN client source (UI + API clients).
- `fluffy-parakeet/README_ANDROID_MODULE.md` — Android native module integration & policies.
- `glowing-journey/README.md` — Backend quickstart, architecture and Docker setup.

**Next steps / common workflows**
- If you want an end-to-end demo: provision the backend, install the native module into an Android test app or use the module sources, run the RN app on an Android device, then start a capture and send it to the backend for analysis.
- If you want CI/local dev: add a top-level `docker-compose.yml` that orchestrates `glowing-journey` services and an emulator/device pipeline for the RN app.

If you'd like, I can:
- Add a `README` inside `cuddly-goggles/` with platform-specific run steps.
- Create a small top-level `docker-compose.yml` wiring the backend and dependencies.
- Add development scripts to the RN `package.json` for easier Android emulation.

— End of overview —
