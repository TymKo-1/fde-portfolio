# Relay — customer onboarding with TensorPass AI Connect

A small, runnable Solutions Engineer portfolio demo: give implementation teams a customer-readiness console with AI-assisted discovery using **the visitor's own AI account**. This is an independent AI-assisted prototype built for the TensorPass application; it is not an official TensorPass product or a production deployment. All workspaces and checkpoints are fictional.

## Why this problem

Implementation teams need to answer questions such as “What is blocking Atlas Logistics?” without manually reading every onboarding checklist. A conventional hosted chatbot would require the site to manage a provider credential and pay for inference. AI Connect provides the wallet-connected experience; Relay supplies narrowly scoped read-only business data via MCP.

## Run it

Requirements: Node.js 20+ and npm.

```bash
npm ci
npm start
# Open http://localhost:7107
```

- **Without an AI account:** expand a customer checklist or choose one of the clearly labelled deterministic data queries. No sign-in is necessary.
- **With AI Wallet:** use the embedded AI Connect panel to choose your account, approve this site, and ask “What is blocking Atlas Logistics?” The AI should call the read-only workspace tools before answering. Follow the official [AI Wallet instructions](https://tensorpass.app/wallet). This integration does not collect AI provider credentials.
- To enable site-key features, create a key for your own domain using the official [site-key guide](https://github.com/tensorpass/aiconnect#the-site-key), then run `TENSORPASS_SITE_KEY=tpk_... npm start`. Do not paste provider API credentials into Relay. Free answers depend on TensorPass availability; Relay has no default site key.

## Implementation

```mermaid
flowchart LR
  A[Relay browser] --> B[AI Connect Web Component]
  B --> C[Visitor-approved AI Wallet]
  C --> D[Visitor's AI provider]
  B --> E[Local Streamable HTTP MCP]
  E --> F[Fictional checkpoint catalog]
  A --> G[Read-only dashboard API]
  G --> F
```

| Component | Responsibility |
| --- | --- |
| `@tensorpass/aiconnect-elements@0.1.30` | Real embedded SDK, connect window, suggestions, tool labels and streaming conversational UI |
| `@tensorpass/aiconnect@0.1.30` | Integration-test client: actual `McpToolSource` and `runConversation` |
| `server.mjs` | Same-origin HTTP and stateless MCP transport (official MCP SDK) |
| `catalog.mjs` | Three read-only tools, argument validation, synthetic source-of-truth data |
| `public/` | Responsive readiness dashboard with explicit non-AI fallback |

### Tools

- `list_workspaces`: names, targets and readiness counts.
- `get_workspace`: exact checkpoint states and evidence for a selected ID.
- `list_blockers`: blocked checkpoints with evidence, optionally filtered by workspace.

Try the questions:
- “What is blocking Atlas Logistics?” Expected source: Data import; missing shipment_id mapping.
- “Which workspaces need API access help?” Expected source: Ember Commerce; sandbox HTTP 429.
- “Which customer is ready?” Northstar Studio has 4/4 complete checks; the assistant should not promise production readiness.

## Verification

```bash
npm test
npx playwright install chromium
npm run test:browser
```

Six automated Node tests pass, including discovery and a real MCP request from the installed TensorPass SDK, and its actual conversation tool-loop using a **scripted mock model**. Browser smoke checks pass at 1440px and 390px: SDK Web Component initialized, checklist expansion works, both deterministic queries work, and no horizontal overflow or uncaught page exceptions. The smoke test saves screenshots under `test-results/`.

**Limit:** Live inference through a real signed-in wallet and site-key/free-answer behavior have not been tested. No AI provider credentials were used and no subscription was purchased. The model response in the integration test is intentionally scripted, not evidence of live inference. Deployment and production monitoring are outside this demo.

## Security and handoff

The public demo uses only synthetic data; the tools are read-only, server-side validated, and need no provider secrets. Cross-origin browser requests, oversized MCP request bodies, unknown tools and unsupported arguments are rejected. Tool descriptions and the assistant system prompt require grounding and treat tool text as data. No write or approval-sensitive tool is available. For a real customer, implement authentication and per-tenant authorization on every tool, rate limits, data minimization, audit logging, network/HTTPS deployment safeguards, and prompt-injection evaluations. Read-only annotation or prompt restrictions are not substitutes for authorization.

References: [AI Connect SDK](https://github.com/tensorpass/aiconnect) (Apache-2.0), [developer documentation](https://tensorpass.app/docs). All application code was created for this demo with AI assistance; it uses the published packages, not a modified SDK.
