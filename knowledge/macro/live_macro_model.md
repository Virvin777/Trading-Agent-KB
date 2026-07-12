# Live Macro Model (v2)

**Status:** normative. This point-in-time model operates under `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `scoring.yaml`. It defines contracts, not live connectivity. No provider is bundled or endorsed. Any required live feed not explicitly configured in the provider registry is **mandatory unavailable => NO_TRADE**; never invent providers, releases, forecasts, revisions, yields, correlations, or performance.

## 1. Macro provider registry contract

Before use, each feed MUST have a versioned registry entry containing: `registry_key`, legal provider name, dataset/series ID, asset/currency coverage, field mapping and units, nominal/real/seasonal-adjustment basis, source timezone and IANA calendar, release timestamp semantics, publication/revision policy, polling cadence, entitlement, expected latency, TTL, mandatory flag, and fallback policy. Each observation carries registry key, provider observation ID, value, unit, period, vintage, `scheduled_at`, provider `observed_at`, local `received_at`, status, and sequence/checksum when available.

There is no implicit fallback. Cross-provider substitution creates a new series and restarts calibration/warm-up. A configured fallback may be used only when its mapping and priority are deterministic and is logged. All engine instants are RFC 3339 **UTC**; source-local timestamps are converted with the registry's historical timezone rules. Unknown/ambiguous timestamps, stale or partial mandatory series, and clock skew violations produce `NO_TRADE`.

## 2. Event lifecycle, surprise, and revisions

Calendar records follow `scheduled -> active -> released -> revised` or `cancelled` and the inclusive blackout windows in `rules/v2/calendar.yaml`. Scheduled metadata is usable after receipt; actual values only after `released_at <= as_of`; revisions only after `revised_at <= as_of`. Store every vintage. Never overwrite the value visible to an earlier decision.

For release `i`, standardized surprise is `z_i = clip((actual_i-consensus_i)/sigma_i, -3, 3) * polarity`, where `sigma_i` is the sample standard deviation of the prior 20 causally available first-release errors for the same series and transformation, excluding `i`. Minimum history is 12; otherwise surprise is unavailable. `polarity` (+1/-1) is a registry field indicating whether a higher result is normally currency-positive; unknown polarity is unavailable. Consensus must identify provider, contributor cutoff, count, timestamp, and vintage. No consensus or zero sigma means no surprise score, never zero surprise.

Revision surprise is separate: `(revised-prior_vintage)/revision_sigma`, available only at `revised_at`, clipped to +/-3 and decayed from that time. It cannot retroactively alter first-release surprise.

## 3. Rates, yields, DXY, and transformations

Policy expectation uses a registered market-implied or published-policy series; yield uses like-for-like sovereign maturity and close timestamp. Default horizons are 2-year nominal yield and policy rate. For currencies A/B:

- **rate differential:** `policy_A - policy_B` and 20-business-day change.
- yield differential: `nominal_2y_A - nominal_2y_B` and change.
- **real yield:** inflation-linked 10-year yield when directly registered; otherwise `nominal_10y - registered inflation_expectation_10y`, explicitly labeled proxy. Never mix maturities silently.
- real-yield differential: `real_10y_A-real_10y_B`.

DXY is an external USD factor only when an entitled, registered DXY series is present. No homemade basket may be labeled DXY. Use closed observations with known timezone and TTL. Level signals use 20/60-business-day z-scores; changes use 5/20-day returns. Each needs the full window plus current observation.

## 4. Decay, component normalization, and currency scores

Every component is clipped to `[-3,3]` then mapped to `[-1,1]` by division by 3. Event impulse decay is `x(t)=x0*2^(-age/half_life)` from release/revision availability; defaults: Tier 1 = 3 business days, Tier 2 = 2, Tier 3 = 1. Rate/yield trend half-life is 20 business days; risk/commodity factor half-life is 5. Newer valid observations replace continuing level components but event impulses add and are clipped. Missing is not zero.

Default currency score, only when all mandatory configured components are available:

`currency_score = 0.35*policy_and_2y + 0.20*inflation_surprise + 0.15*growth_labor_surprise + 0.15*real_yield + 0.10*risk_factor + 0.05*commodity_factor`

Each composite is a weighted available registry mapping with sign fixed before observation; weights are renormalized only among components explicitly configured optional. Policy/2y and release components are mandatory for an executable macro-aligned FX decision by default. Scores are clipped to `[-1,1]` and retain component provenance.

For pair BASE/QUOTE, calculate exactly `pair_differential = base_score - quote_score`. Directional macro state: bullish if `>= +0.25`, bearish if `<= -0.25`, neutral otherwise. A pair must never be scored by adding independent bullish labels. USD factor sign is naturally handled by base/quote ordering; DXY cannot be counted twice inside USD score and as an extra pair term.

## 5. Dynamic correlations and significance

Static folklore correlations are context only. A **dynamic correlation** uses synchronized closed daily log returns, same UTC cutoff, pairwise complete observations, 60-business-day rolling Pearson correlation, minimum 45 paired returns. Also compute 20-day correlation for change detection. Winsorize each return series at causal expanding 1st/99th percentiles after 100 observations; no future sample statistics.

A correlation is actionable only when `abs(r60)>=0.30`, its sign agrees with `r20`, and at least 10 observations have passed since a sign change. If the signs disagree, correlation state is unstable and contributes zero; if required for risk classification, unknown means `NO_TRADE`. Correlation is not causation and supplies no standalone direction.

## 6. Regime state, hysteresis, and state changes

Regime inputs may include global equity return/volatility, credit spread, rates volatility, commodity factors, and DXY only when registered. Normalize each with a causal 252-business-day rolling z-score (minimum 126). Default risk composite is the configured equal-weight mean after fixed signs; fewer than all mandatory inputs makes it unavailable.

Use **hysteresis**: enter risk-off after composite `>= +1.0` for 3 consecutive closed daily observations; exit only after `<= +0.50` for 3. Enter risk-on at `<= -1.0` for 3; exit after `>= -0.50` for 3. Otherwise retain prior state; initial state is neutral after 3 valid observations. Regime changes are effective at the final confirming observation and are not backdated.

## 7. Currency driver registry

Registry mappings SHOULD cover: USD (Fed expectations, US 2y/real yields, inflation/labor/growth, DXY); EUR (ECB, euro-area inflation/growth, core/periphery spreads); GBP (BoE, wages/inflation/growth); JPY (BoJ, JGB yields, intervention risk and global risk); CHF (SNB, inflation and defensive risk); CAD (BoC, Canada data and oil); AUD (RBA, Australia data, China/industrial commodities); NZD (RBNZ, New Zealand data, dairy/risk). These are hypotheses, not fixed signs: commodity/risk betas require valid dynamic-correlation state and must not duplicate release/rate components.

## 8. Decision and audit policy

Macro can emit `macro_alignment` only after pair/instrument mapping, freshness, lifecycle, warm-up, decay, and provenance pass. Neutral or unavailable optional context yields no points. Calendar gates always precede scoring. Store component values, raw observation IDs/vintages, transformations, weights, effective timestamps, registry version, regime state, and pair differential. This model predicts no release and claims no historical or live performance.
