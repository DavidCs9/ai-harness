---
name: pareto-analysis
description: Compare alternatives with conflicting quantitative objectives, identify Pareto dominance and the efficient frontier, visualize trade-offs, and find a defensible knee point or sweet spot. Use for price-performance, cost-quality, risk-return, latency-throughput, and similar comparisons, including requests in Spanish for análisis de Pareto or mejor costo-beneficio. Not for the 80/20 rule or Pareto frequency charts.
---

# Pareto Analysis

## Goal

Turn a comparison into a decision: identify efficient alternatives, quantify trade-offs, and recommend a sweet spot when the evidence supports one. Do not invent a universal optimum.

## Workflow

1. **Frame the decision.** Identify the alternatives, decision context, objectives, units, whether each objective is minimized or maximized, and hard constraints (budget, quality floor, compatibility, etc.). Infer reasonable defaults and disclose them; ask only when an essential ambiguity blocks meaningful analysis. Apply hard constraints before comparing feasible options.
2. **Gather comparable data.** Prefer primary sources and independent benchmarks; verify current prices, specifications, and dates when relevant. Use the same test, version, workload, and cost basis wherever possible. Distinguish observed values, estimates, and missing data. Do not treat missing values as zero or combine incompatible scores. If cost depends on usage, state the workload assumptions and use a consistent total cost or price unit. Cite sources. Exclude incomplete or incomparable points from the computed frontier, but report them separately.
3. **Compute dominance.** For feasible alternatives with complete comparable data, A dominates B if A is at least as good on every objective and strictly better on at least one. Convert minimization objectives to negative values for a common maximize convention if useful. An alternative is Pareto-efficient iff no other feasible alternative dominates it. Identical objective vectors do not dominate each other. Compute with unrounded values; show rounded values only for display. For example:

   ```python
   # rows: (name, objective_values); all objective values oriented to maximize
   def dominates(a, b):
       return all(x >= y for x, y in zip(a, b)) and any(x > y for x, y in zip(a, b))

   frontier = [a for a in rows if not any(dominates(b[1], a[1]) for b in rows)]
   ```

4. **Visualize.** For two objectives, make a scatter plot with labeled axes, units and optimization directions. Unless specified otherwise, put benefit/performance on X (higher is better) and cost/risk on Y (lower is better). Highlight nondominated points and connect them in X order; mute dominated points. Label important alternatives, avoid overlaps, and clearly mark any estimated values. Use log scales only when useful, disclose them, and never allow axis transformations to silently change the knee calculation. A connecting line is a visual guide, not evidence of attainable intermediate options. For more than two objectives, compute dominance across all objectives; explicitly label any 2D projection as such and do not imply it is the full frontier.
5. **Find a defensible sweet spot.** First honor explicit user preferences or hard thresholds. On a two-objective frontier with at least three distinct points and nonzero ranges, optionally normalize both objectives to [0,1] using the feasible frontier ranges, orient both to maximize, and identify the interior point with the largest positive perpendicular distance toward the ideal corner (1,1) from the chord joining the two extreme efficient points. Treat this as a candidate knee, not a theorem of optimality. Do not force a knee when points are nearly collinear, the frontier is sparse, there are multiple comparable knees, or the result is sensitive to normalization. Compare neighboring frontier points with absolute and relative changes, and marginal cost per unit of added benefit where meaningful. If uncertainty or different usage scenarios change the frontier or knee, show that sensitivity. For three or more objectives, use stated preferences or constraints to shortlist candidates instead of imposing an arbitrary 2D knee.
6. **Recommend.** Explain which alternative is the practical sweet spot and why, or explicitly state why no unique sweet spot is justified. Identify the cheapest feasible efficient alternative and the highest-performance feasible efficient alternative. Explain which options are dominated and by whom. Include other factors that could reverse the recommendation (reliability, latency, privacy, switching costs, uncertainty). Avoid treating benchmark percentages as linear measures of intelligence or utility. Do not invent weights, and do not present benefit/cost ratios as universally meaningful.

## Default deliverable

Respond in the user's language, concisely by default:

- A direct takeaway and recommended candidate (if justified).
- A scatter plot with the Pareto frontier and candidate knee, when two comparable objectives exist and chart rendering is available. Otherwise provide a clearly labeled table; do not claim a plot was generated.
- A table with alternatives, raw metrics and units, efficient/dominated status, and supporting sources. Name at least one dominating alternative for each dominated point when practical.
- A short quantitative explanation of the key marginal trade-off.
- Relevant assumptions, data gaps, uncertainty, and sensitivity. Clearly distinguish observed costs from modeled or effective costs.

## Quality checks

- Verify objective directions, units, constraints, benchmark versions, and arithmetic.
- Verify every efficient point is actually nondominated and every dominated point has a valid dominator.
- Verify chart positions, frontier, and table all agree; no rounded values determine dominance.
- Never fabricate prices, metrics, benchmarks, citations, or precision. If evidence is insufficient, provide a partial analysis and state what remains unknown.
- Do not confuse Pareto efficiency with the Pareto 80/20 principle.

## Example triggers

- "Haz un análisis de Pareto de estos modelos: coding vs. costo. Encuentra el sweet spot."
- "Compare these cloud configurations on latency and monthly spend."
- "Which laptop offers the best price-performance trade-off? Plot the efficient frontier."
- "Compare these options across cost, reliability, and throughput; eliminate dominated choices."
