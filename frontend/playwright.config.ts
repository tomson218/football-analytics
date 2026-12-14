import { defineConfig } from '@playwright/test';

const isCI = Boolean(process.env.CI);

// End-to-end tests: Chromium, the Vite dev server and the real API with its model.
// Locally a running `docker compose up` (or pnpm dev and uvicorn) is reused.
export default defineConfig({
    testDir: 'e2e',
    use: {
        baseURL: 'http://localhost:5173',
        trace: 'retain-on-failure',
    },
    webServer: [
        {
            // needs the backend dependencies, e.g. the activated venv
            command: 'python -m uvicorn api.main:app --port 8080',
            cwd: '../backend',
            url: 'http://localhost:8080/docs',
            reuseExistingServer: !isCI,
        },
        {
            command: 'pnpm dev --port 5173 --strictPort',
            url: 'http://localhost:5173',
            reuseExistingServer: !isCI,
        },
    ],
});
