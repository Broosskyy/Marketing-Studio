# Monetization and rankings — V0.10 implementation boundary

## Working locally
- Hero XP and permanent equipment inventory. Weapon adds damage, armor adds special-attack damage, amulet adds percentage coin rewards. Hero progress survives prestige.
- Every cleared board earns one chest, boss destruction earns another. Each chest yields one of three equipment slots, uniformly selected; rarity odds 60% common, 30% rare, 8% epic, 2% legendary. Duplicate gear yields fixed coins. Chests cannot be bought.
- Wardrobe (shop tab SKINS): looks only, catalogue in `core/cosmetics.gd`. Most are earned with coins, crystals, goals or free pass tiers. Items planned for real money can be tried on but never obtained: `owned()` returns false for them because no verified purchase exists. All payment and advertisement actions are disabled.
- Local personal records, explicitly not a global leaderboard.

## Production integration contract (not yet implemented)
- Android: supported Play Billing integration, authoritative verification and acknowledgement/consumption as appropriate. Web/desktop: compatible payment provider, hosted checkout and verified webhooks. Never put credentials or purchase-grant logic in public client code.
- Rewarded video: explicit opt-in, fixed 250 in-game coins, no loss for declining. Provider verification, unique reward event IDs, idempotent fulfillment, frequency limits and applicable consent/age treatment. No rewarded ad for a random chest.
- Payments: show actual provider price, currency, exact contents and paid advantages; no hidden power boosts, false discounts, or paid random items. Free progression and all equipment remain available without payment.
- Backend: isolated project/database, authenticated player IDs, server-owned inventory and entitlement ledger; atomic transaction with unique provider/event IDs; verify signatures and receipts. Local saves are untrusted and cannot become paid entitlements.
- Global rankings: server-authoritative game sessions and replay/score validation, separate overall progression and normalized gear-free competitive ladder. No fabricated players or client-submitted arbitrary scores. Public display names, opt-out and moderation. No rewards with real monetary value.
- Test hosting remains non-commercial. Activate neither ads nor live checkout on Vercel Hobby; first select compliant hosting and provider setup. Do not incur new costs without owner approval.

## Release gates
Provider sandbox tests, replay/duplicate callback tests, consent and store policy review, refund handling, cross-platform entitlement decisions, honest price/odds disclosure, stable Android signing, real-device QA. Do not claim production monetization or online rankings until these exist.


## Destroyer Pass, V0.11
Season 1 is permanent, 30 tiers at 100 pass XP per tier. Gameplay grants 1 XP per normal object, 16 per boss, 20 per cleared board and 40 per claimed daily mission. Free claims grant fixed coins and hero XP, plus an earned chest at each fifth tier and cosmetic color at tiers 10, 20 and 30. Premium preview: 4.99 EUR proposed, no checkout, looks only (one on every fifth tier); no coins, no XP, no paid random chests. Premium claims always reject locally. Production entitlement must be verified server-side and grants idempotent by player, season, tier and track. No deadline, no paid skips, no misleading price or countdown.
