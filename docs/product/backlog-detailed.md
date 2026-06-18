# Detailed Backlog: Bot Marketplace (MVP Phase)

**Last updated:** 2026-05-06  
**Status:** Based on actual code inspection of 16 controllers + 54 use cases

---

## Current Build Status by Feature Area

### ✅ COMPLETED (MVP-Ready APIs)

#### Authentication & User Management
- **RegisterUserUseCase** ✅ — User registration with email/password
- **AuthenticateUserUseCase** ✅ — JWT login with access/refresh tokens
- **RefreshAccessTokenUseCase** ✅ — Token refresh workflow
- **GetCurrentUserProfileUseCase** ✅ — Fetch current user details
- **UpdateCurrentUserPreferencesUseCase** ✅ — Update user settings
- **ListCurrentUserApiKeysUseCase** ✅ — List API keys for developers
- **CreateCurrentUserApiKeyUseCase** ✅ — Generate new API key
- **DeleteCurrentUserApiKeyUseCase** ✅ — Revoke API key
- **ListCurrentUserLoginActivitiesUseCase** ✅ — Login history/audit

**Endpoints:**
- `POST /api/v1/auth/register` — Create user account
- `POST /api/v1/auth/login` — Authenticate user
- `POST /api/v1/auth/refresh` — Refresh JWT token
- `GET /api/v1/users/me` — Get profile
- `PUT /api/v1/users/me/preferences` — Update preferences
- `GET /api/v1/users/me/api-keys` — List developer API keys
- `POST /api/v1/users/me/api-keys` — Create API key
- `DELETE /api/v1/users/me/api-keys/{apiKeyId}` — Delete API key
- `GET /api/v1/users/me/login-activities` — Audit login history

#### Bot Management (Creator View)
- **RegisterBotUseCase** ✅ — Create new bot (name, description, metadata)
- **ListDeveloperBotsUseCase** ✅ — Get my bots (creator view)
- **ListPublicBotsUseCase** ✅ — Marketplace discovery with search/sort/filter
- **GetBotDetailUseCase** ✅ — Bot detail page with metadata

**Endpoints:**
- `POST /api/v1/bots/register` — Register new bot
- `GET /api/v1/bots/my-bots` — Creator's bot list
- `GET /api/v1/bots?q=xxx&sort=-return&asset=BTC` — Public bot discovery
- `GET /api/v1/bots/{botId}` — Bot detail snapshot

**Data Available:**
- Bot ID, name, description, owner/creator ID
- API key, secret key (for HMAC signing)
- Metadata (asset pairs, exchange type, risk level)

#### Subscription Lifecycle
- **SubscribeBotUseCase** ✅ — User subscribes to bot (creates wsToken)
- **ListMySubscriptionsUseCase** ✅ — Get active subscriptions (user view)
- **UnsubscribeFromBotUseCase** ✅ — Cancel subscription
- **SubscribeToBotUseCase** ✅ — Admin/bot view of subscriptions
- **ListActiveSubscriptionsForBotUseCase** ✅ — Creator view: who subscribed
- **ConnectExecutorToSubscriptionUseCase** ✅ — Verify wsToken before WebSocket

**Endpoints:**
- `POST /api/v1/subscriptions/{botId}` — Subscribe to bot
- `GET /api/v1/subscriptions` — My active subscriptions
- `GET /api/v1/subscriptions/{botId}/active` — Creator view: subscribers
- `POST /api/v1/subscriptions/{botId}/connect` — Executor connects with wsToken

**Data Available:**
- wsToken (unique per subscription, for WebSocket auth)
- Subscription status (ACTIVE, PAUSED, CANCELLED)
- Created date, subscription metadata
- Bot-to-subscriber mapping

#### Signal Ingestion & Dispatch
- **CaptureSignalUseCase** ✅ — Bot sends signal (HMAC validated)
- **ListSignalsUseCase** ✅ — Query signal history
- **ResolveBotRoutingTargetsUseCase** ✅ — Find subscribers for signal routing
- **@RequireBotSignature** ✅ — HMAC signature validation interceptor

**Endpoints:**
- `POST /api/v1/signals` — Bot submits signal (needs HMAC signature)
- `GET /api/v1/signals?status=ALL&limit=50` — Signal history

**Data Available:**
- Signal ID, timestamp, payload
- Routing targets (which subscribers get this signal)
- Execution status (PENDING, DELIVERED, etc.)

#### Execution Events & History
- **SyncExecutionEventUseCase** ✅ — Executor reports order status (PLACED, FILLED, CLOSED)
- **EventHistoryController** ✅ — REST endpoint for event queries
- **ListSystemExecutionLogsUseCase** ✅ — System-wide execution audit

**Endpoints:**
- `GET /api/executor/events?signalId=xxx&fromSequence=0&limit=50` — Event history
- `GET /api/executor/logs` — System execution logs

**Data Available:**
- Execution event ID, sequence, timestamp
- Order lifecycle states (PLACED → FILLED → CLOSED)
- Execution details (price, quantity, commission)

#### Performance Analytics (Partial)
- **GetStrategyDetailUseCase** ✅ — Strategy metadata & creator info
- **GetStrategyMetricsUseCase** ✅ — Performance metrics (return, drawdown, Sharpe)
- **GetStrategyPerformanceSeriesUseCase** ✅ — Time series for chart (range: 1D, 1W, 1M, 3M, all)
- **ListStrategyTradesUseCase** ✅ — Trade log pagination (asset filter)

**Endpoints:**
- `GET /api/v1/strategies/{strategyId}` — Strategy detail
- `GET /api/v1/strategies/{strategyId}/metrics?feeMode=RAW` — Performance metrics
- `GET /api/v1/strategies/{strategyId}/performance-series?range=1M` — Equity curve
- `GET /api/v1/strategies/{strategyId}/trades?page=0&size=20&asset=BTC` — Trade log

**Data Available:**
- Total return %, drawdown %, Sharpe ratio, win rate
- Time series points (timestamp, equity)
- Individual trades with timestamps, side, entry/exit prices

#### Dashboard (Paper Trading + Live)
- **GetDashboardOverviewUseCase** ✅ — KPI snapshot (equity, today PnL, active bots)
- **GetDashboardEquitySeriesUseCase** ✅ — Equity history chart (range parameter)
- **GetDashboardExchangeAllocationUseCase** ✅ — Exchange breakdown (which exchange, how much)
- **GetPaperSessionSummaryUseCase** ✅ — Paper trading session state
- **ListPaperSignalsUseCase** ✅ — Paper trading signals received
- **ListPaperExecutionLogsUseCase** ✅ — Paper trading execution log
- **CreatePaperOrderUseCase** ✅ — Simulate trade (for testing)
- **PausePaperSessionUseCase** ✅ — Pause paper trading
- **ResumePaperSessionUseCase** ✅ — Resume paper trading

**Endpoints:**
- `GET /api/v1/dashboard/overview` — Main dashboard snapshot
- `GET /api/v1/dashboard/equity-series?range=1W` — Equity chart
- `GET /api/v1/dashboard/exchange-allocation` — Exchange breakdown
- `GET /api/v1/paper/session` — Paper session status
- `GET /api/v1/paper/signals?status=ALL&limit=50` — Paper trading signals
- `GET /api/v1/paper/logs?cursor=xxx&limit=50` — Paper execution log
- `POST /api/v1/paper/orders` — Create test order
- `POST /api/v1/paper/session/pause` — Pause paper session
- `POST /api/v1/paper/session/resume` — Resume paper session

**Data Available:**
- Total equity, today PnL, win rate
- Active bot count, exchange list
- Paper trading orders with fill status

#### Content & Marketing (Partial)
- **ListBlogPostsUseCase** ✅ — Blog posts list (pagination + search + category)
- **ListResearchReportsUseCase** ✅ — Research reports list
- **ListResearchLibraryFilesUseCase** ✅ — Research files/documents
- **GetMarketOverviewUseCase** ✅ — Market data snapshot
- **ListAcademyCoursesUseCase** ✅ — Training course list
- **GetAcademyMetricsUseCase** ✅ — Training progress/stats

**Endpoints:**
- `GET /api/v1/content/blog/posts?page=0&size=12&q=xxx&category=yyy` — Blog list
- `GET /api/v1/content/research/reports?page=0&size=12&category=xxx` — Research list
- `GET /api/v1/content/research/reports/library?limit=8` — Research library files
- `GET /api/v1/market/overview` — Market data snapshot
- `GET /api/v1/academy/courses` — Training courses
- `GET /api/v1/academy/metrics` — User training metrics

#### Leaderboard (Partial)
- **ListLeaderboardStrategiesUseCase** ✅ — Ranked bot list (timeframe, metric, asset, market)
- **ListLeaderboardFeaturedUseCase** ✅ — Featured/promoted bots
- **ListLeaderboardSpotlightsUseCase** ✅ — Spotlight stories

**Endpoints:**
- `GET /api/v1/leaderboard/strategies?timeframe=1M&rankMetric=return&asset=BTC&page=0` — Ranked list
- `GET /api/v1/leaderboard/featured` — Featured bots
- `GET /api/v1/leaderboard/spotlights` — Spotlight bots

#### WebSocket & Real-Time (Infrastructure)
- **ExecutorWebSocketHandler** ✅ — WebSocket endpoint for live signal delivery
- **ExecutorSessionRegistry** ✅ — Track active connections
- **Kafka consumers** ✅ — Subscribe to signal topics
- **Redis routing tables** ✅ — Map botId → subscriber wsTokens
- **Heartbeat/reconnect** ✅ — Connection resilience

**Implementation:**
- `/ws/executor` — WebSocket endpoint for local executors
- Token-based auth on connect
- Signal routing via Kafka
- Automatic reconnect with exponential backoff

---

## 🚨 MISSING (Blocks MVP Launch)

### 1. **Stripe Payment Integration** ❌
- Subscription checkout flow
- Webhook handlers (payment.success, subscription.renewed, subscription.cancelled)
- Payout calculation (creator earnings after platform fee)
- Subscription renewal/cancellation logic
- Refund handling
- Payment history tracking

**Impact:** Without this, marketplace is free-only. Revenue model doesn't work.  
**Work required:** ~3-4 days (Stripe setup + backend integration + webhook handlers)

### 2. **Bot Listing UI (Frontend)** ❌
- Bot discovery page (search, sort by return/risk)
- Bot detail page (performance chart, creator card, subscribe button)
- Subscribe confirmation flow
- Error/empty states

**Impact:** Cannot browse bots without frontend.  
**Work required:** 3-5 days (React/NextJS components, API integration)

### 3. **Creator Dashboard (Frontend)** ❌
- My bots list
- Bot settings (pause/unpublish, edit metadata, update price)
- Earnings display (subscriber count, total revenue, breakdown by bot)
- Subscriber list (who's subscribed to my bot)

**Impact:** Creators can't monitor subscriptions or earnings.  
**Work required:** 2-3 days (UI + API integration)

### 4. **Subscriber Dashboard (Frontend)** ❌
- Active subscriptions list
- Live PnL per bot (from performance metrics)
- Controls (pause/unsubscribe)
- Execution log viewer

**Impact:** Subscribers can't see what their bots are doing.  
**Work required:** 2-3 days (UI + API integration)

### 5. **Creator Publishing Flow (Backend)** ⚠️ Partial
- **Missing:** Publish bot to marketplace (set price, visibility, description)
- **Missing:** Update bot metadata (price, description, risk level, asset pairs)
- **Missing:** Unpublish/pause bot
- **Existing:** RegisterBotUseCase creates bot, but no "publish to marketplace" action

**Work required:** 1-2 days (add PublishBotUseCase, UpdateBotMetadataUseCase, UnpublishBotUseCase)

### 6. **Creator Earnings/Payout System** ❌
- Calculate creator earnings (total revenue × creator share %)
- Track payout status (earned vs. pending vs. paid)
- Payout history
- Payout method setup (bank account, crypto address)
- Payout execution (send money to creator)

**Impact:** Creators can't see how much they've earned or when they'll get paid.  
**Work required:** 3-4 days (payout logic, bank integration or crypto handler)

### 7. **Risk/Verification Layer** ❌
- Bot verification (requires backtest proof or creator verification)
- Risk labels (low/medium/high based on drawdown/leverage)
- Disclaimer flow (user confirms they understand risks)
- Fraud detection (identify scam bots)

**Impact:** Unvetted/bad bots can damage trust.  
**Work required:** 2-3 days (policy definition + enforcement)

### 8. **UI State Management** ⚠️ Partial (API ready, UI missing)
- Loading states (while fetching bots/subscriptions/performance)
- Error states (API errors with retry buttons)
- Empty states (no bots found, no subscriptions)
- Success feedback (subscription created, unsubscribe confirmed)

**Impact:** UX feels incomplete without states.  
**Work required:** 1-2 days (UI component work)

### 9. **Analytics & Reporting** ⚠️ Partial
- **Implemented:** Performance metrics exist (return, drawdown, Sharpe, win rate)
- **Missing:** Creator earnings report (revenue by bot, over time)
- **Missing:** Platform metrics dashboard (total GMV, creator count, subscriber count)
- **Missing:** Subscriber P&L report (profit/loss per subscription)

**Work required:** 1-2 days (add report endpoints)

### 10. **Email & Notifications** ❌
- Payment receipt emails
- Subscription confirmation
- Bot update notifications (creator paused/unpaused bot)
- Weekly performance email to subscribers
- Low balance warning for creators

**Impact:** Users don't know about important events.  
**Work required:** 2-3 days (email service integration)

---

## Phase 1 MVP Feature Checklist

### Week 1-2: Research & Planning
- [ ] Run 5 creator interviews (validate pricing, pain points, feature wishlist)
- [ ] Run 5 subscriber interviews (validate trust model, performance expectations)
- [ ] Finalize revenue split (20-30% platform take?)
- [ ] Define bot verification process (backtest proof? creator KYC?)

### Week 3-4: Backend Foundation
- [ ] Wire Stripe sandbox account
- [ ] Create CreateStripeSubscriptionUseCase (when user subscribes)
- [ ] Create ProcessPaymentWebhookUseCase (handle Stripe events)
- [ ] Create CalculateCreatorEarningsUseCase (track payouts)
- [ ] Create PublishBotUseCase (set price, visibility, description)
- [ ] Create UnpublishBotUseCase (pause bot)
- [ ] Extend Bot entity with pricing & visibility fields
- [ ] Test end-to-end: subscribe → charge → creator earnings tracked

### Week 5-6: Frontend (Marketplace)
- [ ] Build bot listing page (search, sort, filter by risk)
- [ ] Build bot detail page (performance chart, creator card, subscribe button)
- [ ] Integrate Stripe checkout (test with fake card)
- [ ] Integrate creator dashboard (earnings display, subscriber list)
- [ ] Integrate subscriber dashboard (active bots, live PnL)
- [ ] Add loading/error/empty states

### Week 7-8: Polish & Testing
- [ ] E2E tests (creator publish → subscriber subscribe → payment → signal → execution)
- [ ] Security audit (JWT, HMAC signatures, wsToken)
- [ ] Load test (concurrent users, signal throughput)
- [ ] Bug fixes & refinement

### Week 9-10: Alpha Launch
- [ ] Invite 5-10 creators + 50-100 subscribers
- [ ] Monitor: payment success rate, signal delivery latency, creator satisfaction
- [ ] Collect feedback on UI, performance, trust
- [ ] Iterate on high-impact bugs

---

## Detailed Work Breakdown (Estimated)

### Backend Tasks (High Priority)
| Task | Use Cases | Effort | Days |
|------|-----------|--------|------|
| Stripe integration | CreateStripeSubscriptionUseCase, ProcessPaymentWebhookUseCase | 🔴 Hard | 3-4 |
| Creator earnings | CalculateCreatorEarningsUseCase, GetCreatorEarningsUseCase | 🔴 Hard | 2-3 |
| Bot publish flow | PublishBotUseCase, UpdateBotMetadataUseCase, UnpublishBotUseCase | 🟡 Medium | 1-2 |
| Extend entities | Bot + Pricing + Visibility fields | 🟡 Medium | 1 |
| Email service | Transactional email for receipts, notifications | 🔴 Hard | 2-3 |

### Frontend Tasks (High Priority)
| Component | Pages | Effort | Days |
|-----------|-------|--------|------|
| Bot discovery | /bots, /bots/{botId} | 🔴 Hard | 3-4 |
| Checkout flow | Stripe modal, confirmation | 🟡 Medium | 1-2 |
| Creator dashboard | /dashboard/creator/bots, earnings, settings | 🔴 Hard | 2-3 |
| Subscriber dashboard | /dashboard/subscriber/subscriptions, PnL | 🔴 Hard | 2-3 |
| States | Loading, error, empty, success | 🟡 Medium | 1-2 |

### Quality Assurance (Critical Path)
| Task | Scope | Effort | Days |
|------|-------|--------|------|
| E2E tests | Full marketplace flow (publish → subscribe → execute) | 🔴 Hard | 2-3 |
| Security audit | JWT, HMAC, wsToken, payment data | 🔴 Hard | 2 |
| Load testing | Concurrent subscriptions, signal throughput | 🟡 Medium | 1-2 |
| Manual regression | Marketplace + payment + dashboard flows | 🟡 Medium | 1-2 |

---

## Data Model Changes Needed

### Bot Entity
**Current:**
- botId, apiKey, secretKey, metadata, createdAt

**Needed for MVP:**
- `price` (monthly subscription cost in USD)
- `visibility` (DRAFT, PUBLISHED, ARCHIVED)
- `description` (long-form description for marketplace)
- `riskLevel` (LOW, MEDIUM, HIGH)
- `tradingPair` (display-only label such as "BTC/USDT")
- `creatorVerified` (boolean: has creator been KYC'd?)
- `backTestUrl` (link to external backtest proof)

### Subscription Entity
**Current:**
- subscriptionId, botId, userId, wsToken, status

**Needed for MVP:**
- `stripeSubscriptionId` (link to Stripe subscription record)
- `monthlyPrice` (snapshot of price at time of subscription)
- `startDate`, `nextBillingDate`, `cancelledAt` (for subscription lifecycle)
- `paymentStatus` (ACTIVE, PAST_DUE, CANCELLED)

### New Entity: CreatorEarnings
- `earningId`, `creatorId`, `botId`
- `month`, `totalRevenue` (subscription charges)
- `platformFee` (20-30% of revenue)
- `creatorPayout` (70-80% of revenue)
- `payoutStatus` (EARNED, PENDING, PAID)
- `paidAt` (timestamp)

### New Entity: BotListingSnapshot (for marketplace cache)
- `botId`, `creatorId`, `botName`, `description`
- `currentReturn%`, `currentDrawdown%`, `subscriberCount`
- `createdAt`, `lastSignalAt` (for "active" indicator)
- `riskLevel`, `tradingPair`

---

## Integration Points with Existing APIs

### Already Connected & Working
1. **Bot discovery** — `GET /api/v1/bots` works, returns all public bots with metadata
2. **Subscription creation** — `POST /api/v1/subscriptions/{botId}` works, generates wsToken
3. **Performance data** — `GET /api/v1/strategies/{strategyId}/metrics` works, returns return/drawdown/Sharpe
4. **Signal dispatch** — WebSocket receives signed signals from bots
5. **Event history** — `GET /api/executor/events` tracks execution state

### New APIs Needed
1. **Stripe webhook handler** — `POST /api/v1/payments/webhook/stripe` (handle payment events)
2. **Creator earnings** — `GET /api/v1/creators/me/earnings` (show earnings dashboard)
3. **Payout management** — `GET /api/v1/creators/me/payouts` (payout history)
4. **Bot publish** — `POST /api/v1/bots/{botId}/publish` (set price, go live)
5. **Subscription cancellation** — `DELETE /api/v1/subscriptions/{botId}` (via Stripe webhook)

---

## Success Criteria for MVP

| Criterion | Target | Measure |
|-----------|--------|---------|
| **Creator activation** | 10+ bots published | Bot count in DB |
| **Subscriber acquisition** | 100+ active subscriptions | Subscription count, payment success rate |
| **Payment flow** | 100% test success in Stripe sandbox | Transaction logs |
| **Signal delivery** | <100ms average latency | Execution event timestamps |
| **Creator payout** | 100% accuracy in earnings calculation | Earnings ledger audit |
| **Uptime** | 99%+ API availability | HTTP 200 rate |
| **Security** | Zero payment/credential leaks | Security audit results |
| **UX** | <5s page load time | Performance monitoring |

---

## Next Immediate Action

**Today (Week 1, Day 1):**
1. Schedule 5 creator interviews (use `docs/product/customer_interview_script.md`)
2. Schedule 5 subscriber interviews
3. Create interview findings doc: `docs/product/interview_findings.md`

**This week (Week 1):**
1. Complete interviews
2. Finalize revenue split (20%, 25%, or 30% platform take?)
3. Define bot verification requirements

**Next week (Week 2):**
1. Create Stripe sandbox account
2. Assign backend team to Stripe integration (3-4 day sprint)
3. Assign frontend team to bot discovery UI (3-5 day sprint)

