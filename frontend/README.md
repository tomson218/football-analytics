# Frontend — Football Analytics

React 19 + TypeScript + Vite web application for predicting the probability that a home football team will not lose a match based on bookmaker odds.

For full project details, see [README.md](../README.md).

## Prediction Form

The main component is a form with 6 fields: 5 bookmaker odds fields and 1 Asian Handicap (HandiSize) field. The form uses the backend field names and, after submission, sends the values to the FastAPI backend, which uses a trained CatBoost 6-feature model to predict the probability of the home team not losing (win or draw).

**Features:**

- **Zod validation** — The schema and its min/max ranges are generated from the backend. Default values are set to the minimum.
- **Odds table** — The fields stand in home, draw and away columns, as bookmakers print them.
- **Feature importance** — Displayed next to each field, fetched dynamically from the API.
- **Loading state** — Spinner shown while waiting for the prediction.
- **Answer panel** — Always visible: a hint before the first prediction, then the predicted probability, the implied probability and the value bet flag, or the error.

## Styles

All styles are in `src/index.css`. The look (a teletext football page) and its rules are in [DESIGN.md](../DESIGN.md):

- **Brand colors** in `@theme`, named after their job: `brand-page`, `brand-panel`, `brand-answer`, `brand-label`, `brand-action`, `brand-error`, ...
- **Fonts** in `src/assets/fonts/`: Jersey 10 for headings and the answer, Archivo for everything else. Both are self-hosted Google Fonts (OFL).
- **shadcn/ui tokens** in `:root` (`--primary`, `--border`, `--ring`, ...). The `Button`, `Card`, `Input`, `Label` and `Spinner` components in `components/ui/` take their colors from them; `--primary` is the action color.
- **One class per styled element** (`site-header`, `answer-panel`, `field-input`, ...) built with Tailwind's `@apply`. They are outside any CSS layer, so they can adjust a shadcn/ui component.

Components use only these class names, so a change of the look happens in that one file.

## Tech Stack

| Technology           | Purpose                                       |
| -------------------- | --------------------------------------------- |
| React 19             | UI framework                                  |
| TypeScript           | Type safety                                   |
| Vite                 | Build tool and dev server                     |
| Tailwind CSS         | Styles, applied in the classes of `index.css` |
| shadcn/ui (Radix UI) | Button, Card, Input, Label and Spinner        |
| TanStack Query       | Server state management (queries + mutations) |
| React Hook Form      | Form state management                         |
| Zod v4               | Schema validation                             |
| Axios                | HTTP client                                   |
| Lucide React         | Icons                                         |

## Folder Structure

```
frontend/src/
├── api/                        # HTTP client and TanStack Query hooks
│   ├── index.ts                # Axios instance with base URL from VITE_API_URL
│   ├── generated/              # Types and Zod schemas generated from the backend (do not edit)
│   ├── mutations/              # Hooks that send data: POST /predict/home-no-lose
│   └── queries/                # Hooks that read data: data stats, feature importance, model metrics
├── components/                 # One component per file, semantic HTML5 tags, no div
│   ├── layout/
│   │   ├── Header.tsx          # Title and links
│   │   └── Footer.tsx          # Project, data and model information
│   ├── prediction/
│   │   ├── PredictionForm.tsx  # Connects the form, the mutation and the result
│   │   ├── OddsForm.tsx        # Form layout and Predict button
│   │   ├── OddsField.tsx       # Label, input and error of one field
│   │   ├── ResultDisplay.tsx   # Prediction result
│   │   └── field-config.ts     # Labels and hints of each field
│   └── ui/                     # shadcn/ui components (Button, Card, Input, Label, Spinner)
├── hooks/                      # Other custom hooks
│   └── use-odds-form.ts        # React Hook Form setup
├── types/                      # All shared types (one file per type)
├── lib/                        # Helper functions
│   ├── utils.ts                # formatPercent
│   ├── odds-error.ts           # Validation messages
│   └── odds-limits.ts          # Input range of each field
├── test/                       # Test helpers: providers and API mocks
├── assets/fonts/               # Self-hosted fonts
├── App.tsx                     # Root component
├── main.tsx                    # Entry point (QueryClientProvider)
└── index.css                   # All styles: brand colors, shadcn/ui tokens, one class per element
```

## Quick Start

### Docker

```bash
docker compose up -d --build
# Frontend available at http://localhost:5173
```

### Local Development

```bash
cd frontend
pnpm install
pnpm dev
```

The dev server runs on `http://localhost:5173`. Make sure the backend API is running on the URL specified by `VITE_API_URL` in the root `.env` file.

### Types and Schemas from the Backend

`src/api/generated/` is generated from `docs/api/openapi.json`. After changing the API models:

```bash
cd backend && python -m api.export_docs
cd ../frontend && pnpm generate
```

### Formatting and Linting

```bash
pnpm format          # format with Prettier
pnpm format:check    # check formatting only
pnpm lint            # ESLint
pnpm test            # unit tests (Vitest)
pnpm test:watch      # rerun the tests on every change
pnpm test:e2e        # end-to-end tests (Playwright), see e2e/
```

### Build for Production

```bash
npm run build
# Output in dist/
```

## Environment Variables

| Variable       | Description                                          |
| -------------- | ---------------------------------------------------- |
| `VITE_API_URL` | Backend API base URL (e.g., `http://localhost:8080`) |

Set in the root `.env` file. Docker Compose passes it to the frontend container automatically.
