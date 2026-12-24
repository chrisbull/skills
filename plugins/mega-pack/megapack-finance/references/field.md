# Model checks

## Discounted cash flow

For end-of-year unlevered free cash flow, use `PV = Σ FCF_t / (1 + WACC)^t`. Under a stable perpetuity, `TV_n = FCF_n × (1 + g) / (WACC − g)` only when WACC exceeds growth. That amount is neither today’s enterprise value nor today’s equity value. Discount that horizon value by `(1 + WACC)^n` before adding it to forecast PV. Add non-operating cash, subtract debt and other senior claims, then divide by diluted shares if appropriate. Do not subtract debt again from an equity cash flow valuation. Report sensitivity to both rate and growth and the terminal share of enterprise value.

## LP bridge

With 60 called and paid, 15 distributed and 54 residual NAV, DPI = 15/60 = 0.25x, RVPI = 54/60 = 0.90x and TVPI = 1.15x. Uncalled commitment is not in the denominator. Zero paid-in makes these multiples undefined. Do not average company-level multiples to get fund performance. For dated IRR use contributions as negative, distributions as positive and ending NAV once at the valuation date. Check sign changes and possible multiple or absent solutions. Apply fees, carry, hurdles and recycling only as specified in the governing terms.

## Compare like with like

Compare enterprise value to an operating measure such as revenue or operating earnings, and equity price to a per-share equity measure. Normalize fiscal window, currency, one-offs and dilution before using the peer median. A loss-making peer does not have a meaningful positive earnings multiple. Report exclusions and show a range rather than using an outlier to force agreement with the discounted model. Reconcile divergent results through growth, margin, leverage and terminal assumptions instead of averaging incompatible numbers.

Local comparison points (names only, not dependencies): financial-model, fund-operations.
