# Marcus Trading - Project Instructions

## 1. Core Mandates

### 🛡️ Separation of Concerns (SoC)
- **UI Components:** Must be purely presentational ("dumb"). They should not handle data fetching, complex state orchestration, or caching logic.
- **Business Logic:** Must be encapsulated in **Custom Hooks** (`@/lib/hooks/`).
- **Data Access:** All API interactions must live in **Domain Services** (`@/lib/services/`).

### 📦 Component Architecture (UX_CONTRACT Compliance)
- **File Size:** No component file should exceed **200 lines of code (LOC)**. Decompose aggressively into smaller sub-components.
- **Layouts:** Use layout components only for structural placement.
- **Cards/Forms:** Extract specific sections into dedicated, pure components.

### 🧩 Types & Interfaces
- **Domain Split:** Do NOT add new types to a single God file. Use domain-specific files under `@/lib/contracts/types/` (e.g., `bot.ts`, `trading.ts`).
- **Re-exports:** Centralize domain types via `@/lib/contracts/types.ts` barrel file for clean imports.

### 🛰️ Data Fetching & Caching (React Query)
- **Query Key Factories:** ALWAYS use factory objects for `queryKey` definitions (e.g., `developerDashboardKeys`). Hardcoded string arrays for keys are forbidden to prevent cache fractures.
- **Cache Invalidation:** Use factory keys for all `invalidateQueries` calls to ensure consistent data refreshing across the terminal.
- **No Manual setQueryData:** Caching logic belongs inside custom hooks, not the UI layer.

### 🚩 Feature Flags
- **Hydration Safety:** ALWAYS use the `useFeatureFlag` hook for conditional logic. Never access `process.env` directly inside UI components to prevent server-client hydration mismatches.

### ❌ Error & Fallback Management
- **Explicit Failures:** Do NOT use silent fallbacks (`withFallback`) in core services. Allow errors to bubble up so they can be handled explicitly by React Query's `isError` or Error Boundaries.
- **Traceability:** Ensure error messages are clear and actionable for both users and debugging agents.

## 2. Directory Structure
- `@/lib/services/`: Domain-driven API services (e.g., `bot.service.ts`).
- `@/lib/hooks/`: Business logic and React Query wrappers (e.g., `useBotMutations.ts`).
- `@/lib/contracts/types/`: Domain-specific TypeScript interfaces.
- `@/lib/validations/`: Zod schemas and type definitions for forms.
- `@/components/ui/`: Atomic Design primitives (shadcn-like).
- `@/components/terminal/`: Feature-specific domain components.
