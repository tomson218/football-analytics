# Frontend — Football Analytics

React 19 + TypeScript + Vite web application for predicting the probability that a home football team will not lose a match based on bookmaker odds.

For full project details, see [README.md](../README.md).

## Prediction Form

The main component is a form with 6 fields: 5 bookmaker odds fields and 1 Asian Handicap (HandiSize) field. The form uses the backend field names and, after submission, sends the values to the FastAPI backend, which uses a trained CatBoost 6-feature model to predict the probability of the home team not losing (win or draw).

**Features:**

- **Zod validation** — The schema and its min/max ranges are generated from the backend. Default values are set to the minimum.
- **Feature importance** — Displayed next to each field, fetched dynamically from the API.
- **Loading state** — Spinner shown while waiting for the prediction.
- **Result display** — Shows predicted probability, implied probability, and whether it's a value bet.

## Tech Stack

| Technology           | Purpose                                       |
| -------------------- | --------------------------------------------- |
| React 19             | UI framework                                  |
| TypeScript           | Type safety                                   |
| Vite                 | Build tool and dev server                     |
| Tailwind CSS         | Utility-first styling                         |
| shadcn/ui (Radix UI) | Accessible UI primitives                      |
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
├── components/                 # One component per file
│   ├── layout/
│   │   ├── Header.tsx          # Its parts are in header/
│   │   └── Footer.tsx          # Its parts are in footer/
│   ├── prediction/
│   │   ├── PredictionForm.tsx  # Connects the form, the mutation and the result
│   │   ├── OddsForm.tsx        # Form layout
│   │   ├── OddsColumn.tsx      # Titled group of fields
│   │   ├── OddsField.tsx       # Label, input and error of one field
│   │   ├── ResultDisplay.tsx   # Prediction result
│   │   ├── field-config.ts     # Labels, icons and hints of each field
│   │   ├── field/              # Parts of OddsField
│   │   ├── result/             # Parts of ResultDisplay
│   │   └── ...                 # FormHeader, SubmitButton, ErrorMessage
│   └── ui/                     # shadcn/ui primitives (a component and its parts share one file)
├── hooks/                      # Other custom hooks
│   └── use-odds-form.ts        # React Hook Form setup
├── types/                      # All shared types (one file per type)
├── lib/                        # Helper functions
│   ├── utils.ts                # Shared helpers
│   ├── odds-error.ts           # Validation messages
│   ├── odds-limits.ts          # Input range of each field
│   └── value-bet.ts            # Value bet label and color
├── App.tsx                     # Root component
├── main.tsx                    # Entry point (QueryClientProvider)
└── index.css                   # Tailwind + shadcn CSS variables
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
