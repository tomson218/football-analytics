---
name: change-api
description: Add or change a FastAPI endpoint, request or response model, field or input range, and carry it through to the frontend types and Zod schemas. Use for any change in backend/api or when a frontend type must change.
---

# Change the API

The Pydantic models are the only source of API types. Never write API types or schemas by hand in the frontend.

1. **Model**: edit or add one file per model in `backend/api/models/` and export it in `backend/api/models/__init__.py`. Field names are snake_case. Put ranges in `Field(ge=..., le=...)`.
2. **Service**: put the logic in `backend/api/services/`. Read data through a view (see the `add-view` skill).
3. **Router**: keep `backend/api/routers/predict.py` thin. Every endpoint needs `response_model`, `summary`, an example response and `@errors_as_http_500`.
   - The docstring is shown in Swagger. Put `Args:` after a `\f` line, so it is not shown there.
4. **Model features**: if the 6 features change, also update `FEATURE_COLS_6` and retrain. Never reorder that list without retraining.
5. **Generate**, in this order:

   ```bash
   cd backend
   python -m api.export_docs
   python -m common.export_code_docs
   cd ../frontend
   pnpm generate
   ```

6. **Frontend**: use the generated types (`@/api/generated/types.gen`) and schemas (`@/api/generated/zod.gen`). Validate responses with `.parse()` in the query or mutation hook. A new form field also needs an entry in `field-config.ts`, a default in `use-odds-form.ts` and a place in `OddsForm.tsx`.
7. **Docs**: update the tables in `docs/API.md`.
8. Run the `check-project` skill.
