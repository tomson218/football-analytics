---
name: add-component
description: Add or change a React component, hook or helper in the frontend following this project's structure. Use for any new UI element, form field, page section, hook or frontend helper.
---

# Add a frontend component, hook or helper

First decide whether it is needed: markup used once and only a few lines long stays in its parent.

| What | Where |
|---|---|
| Component | `src/components/<area>/`, one per file, named after the component |
| Child of one component | subfolder next to its parent, e.g. `prediction/field/` |
| shadcn/ui component | `src/components/ui/`, one file with all its parts; never split it |
| Styles | a class in `src/index.css` (outside any layer), colors from `@theme` and the shadcn tokens |
| Hook that reads data | `src/api/queries/use-<name>.ts` |
| Hook that sends data | `src/api/mutations/use-<name>.ts` |
| Other hook | `src/hooks/use-<name>.ts` |
| Helper function | `src/lib/` |
| Frontend-only type | `src/types/`, one per file |
| API type or schema | generated, see the `change-api` skill |

## Rules that are easy to miss

- Conditions in JSX: `&&` to show or hide, a ternary only to choose between two elements, never `? ... : null`. The condition is a named variable; each comparison gets its own variable above the `return`:

  ```tsx
  const isAboveMin = odds > 1.5;
  const isBelowMax = odds < 9;
  const isInRange = isAboveMin && isBelowMax;
  const hasError = prediction.isError;

  return (
      <>
          {isInRange && <Result />}
          {hasError && <ErrorMessage />}
      </>
  );
  ```

- Import names, never `*`: `import { useState, type ReactNode } from 'react'`.
- Semantic tags instead of `div`: `section`, `article`, `header`, `footer`, `ul`/`li`, `fieldset`/`legend`, headings. Keep the HTML valid: `figcaption` only in `figure`, only `div` may group `dt`/`dd`.
- A `section` without a heading needs `aria-label`. An error message needs `role="alert"`.
- Predicates have positive names: `isDefined`, `hasImportance`.
- Use the shadcn/ui `Button`, `Card`, `Input`, `Label` and `Spinner`, not plain elements.
- Styles: give the element one class named after what it is (`result-card`) and write its look with `@apply` in `src/index.css`. No Tailwind utilities in JSX, and `brand-*` or a shadcn token instead of a raw palette color.

Finish with the `check-project` skill. For a change that should not alter the look, compare screenshots before and after.
