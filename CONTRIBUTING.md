# Propose a programming myth

Use the following template. Run the full experiment before submitting reference data.

## Hypothesis

State a falsifiable claim and identify the baseline and contender.

## Why it is testable

Define the same input and observable output for each implementation. Name
the input sizes, runtime versions and relevant machine conditions.

## What to measure

List workloads, warm-up, sample count, timing boundaries and correctness
checks. Include every timed sample in `results.json` and report median,
p95, sample standard deviation and the 95% median confidence interval.

## Expected verdict shape

Describe the evidence that would lead to **CONFIRMED**, **BUSTED** or
**IT DEPENDS**. State the conditions each verdict would cover. Define any
practical threshold before collecting timings.

## Submission

Add code and documentation under `experiments/<myth-slug>/`, register the
cases with the runner, and regenerate the site. See [README](README.md) for
offline setup and checks.
