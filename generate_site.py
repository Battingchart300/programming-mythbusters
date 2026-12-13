"""Render the static lab site from saved results using only the standard library."""

from html import escape
import json

from lab import (
    CREDIT, EXPERIMENTS, MAIN_SEARCH_SIZES, ROOT, SEARCH,
    crossover, rows, validate, verdict,
)

METHODOLOGY = (
    "Each case has 30 timed samples after warm-up. Criterion uses flat sampling "
    "with a 100 ms warm-up and a 100 ms target measurement window. Its sample "
    "time is divided by the recorded iteration count. pytest-benchmark uses "
    "three warm-up rounds and 30 one-iteration rounds with GC disabled during "
    "timing. Raw elapsed times and iteration counts are retained in collection "
    "order, with zero sample exclusions. The p95 is the nearest-rank percentile "
    "and standard deviation uses the sample denominator N−1. Speedup divides "
    "the baseline median by the contender median. Above 1× favors the contender."
)

CROSSOVER_NOTE = (
    "A win means a strictly lower measured median. The sustained crossover "
    "bracket runs from the last tested size without a binary win to the next "
    "tested size, from which all larger tested sizes favor binary. Untested "
    "sizes and differences near timer resolution remain uncertain."
)


def format_row(spec, row):
    label, _, baseline, contender, speedup = row
    stats = ("median_ns", "p95_ns", "stddev_ns")
    return [label, *(
        f"{measurement[stat] / spec.scale:,.3f}"
        for measurement in (baseline, contender) for stat in stats
    ), f"{speedup:.3f}×"]


def headers(spec):
    return ["Workload", *(
        f"{variant} {stat} ({spec.unit})"
        for variant in (spec.baseline, spec.contender)
        for stat in ("median", "p95", "stddev")
    ), "Speedup"]


def markdown_table(columns, entries):
    def line(cells):
        return "| " + " | ".join(cells) + " |"
    return "\n".join([line(columns), line(["---"] * len(columns)), *(line(row) for row in entries)])


CROSSOVER_COLUMNS = ["Lookup", "First tested binary win", "Sustained crossover bracket"]


def write_readme(slug, results):
    spec = EXPERIMENTS[slug]
    decision = verdict(results)
    tables = ""
    if slug == SEARCH:
        tables += (
            "\n## Crossovers\n\n"
            + markdown_table(CROSSOVER_COLUMNS, crossover(results))
            + f"\n\n{CROSSOVER_NOTE}\n"
        )
    tables += "\n## Results\n\n" + markdown_table(
        headers(spec), (format_row(spec, row) for row in rows(results))
    )
    role = "Indicative CI run" if results["role"] == "indicative-ci" else "Local reference run"
    contents = f"""# {spec.title}

## Hypothesis

{spec.title}.

## Method

{spec.method}

{METHODOLOGY}

{role} started at `{results['started_utc']}`. The [raw results](results.json) include every timed sample.

## Verdict — {decision['status']}

{decision['description']}

**Conditions.** {decision['conditions']}.
{tables}

---

{CREDIT}
"""
    (ROOT / "experiments" / slug / "README.md").write_text(contents, encoding="utf-8")


def html_table(columns, entries, label):
    head = "".join(f'<th scope="col">{escape(name)}</th>' for name in columns)
    body = []
    for name, *data in entries:
        cells = "".join(f"<td>{escape(cell)}</td>" for cell in data)
        body.append(f'<tr><th scope="row">{escape(name)}</th>{cells}</tr>')
    return (
        f'<div class="table-scroll" tabindex="0" role="region" aria-label="{escape(label)}">'
        f'<table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )


def badge(status):
    return f'<span class="badge {status.lower().replace(" ", "-")}">{escape(status)}</span>'


def generate_site():
    index_rows = []
    detail_sections = []
    for slug, spec in EXPERIMENTS.items():
        path = ROOT / "experiments" / slug / "results.json"
        results = json.loads(path.read_text(encoding="utf-8"))
        validate(slug, results)
        decision = verdict(results)
        if decision != results["verdict"]:
            raise ValueError(f"{slug} verdict does not match the saved measurements")
        status = badge(decision["status"])
        index_rows.append(
            f'<tr><th scope="row"><a href="#{slug}">{escape(spec.title)}</a></th>'
            f'<td>{status}</td><td>{escape(decision["description"])}'
            f'<small class="overview-conditions">{escape(decision["conditions"])}</small></td></tr>'
        )
        all_rows = list(rows(results))
        extra = ""
        if slug == SEARCH:
            primary, sweep = [], []
            for row in all_rows:
                size = int(row[1].split("/")[1])
                (primary if size in MAIN_SEARCH_SIZES else sweep).append(row)
            all_rows = primary
            extra = (
                "<h3>Search crossovers</h3>"
                + html_table(CROSSOVER_COLUMNS, crossover(results), "Search crossover results")
                + f"<p>{escape(CROSSOVER_NOTE)}</p>"
                + "<details><summary>Additional search sizes</summary>"
                + html_table(headers(spec), (format_row(spec, row) for row in sweep), "Search size sweep")
                + "</details>"
            )
        measurements = html_table(
            headers(spec), (format_row(spec, row) for row in all_rows), "Benchmark measurements"
        )
        role = "Indicative CI run" if results["role"] == "indicative-ci" else "Local reference run"
        detail_sections.append(f"""
<section class="experiment" id="{slug}">
  <div class="experiment-heading"><h2>{escape(spec.title)}</h2>{status}</div>
  <p>{escape(decision['description'])}</p>
  <p class="conditions"><strong>Conditions</strong> {escape(decision['conditions'])}</p>
  <p class="run">{role} · <time datetime="{escape(results['started_utc'])}">{escape(results['started_utc'][:10])}</time></p>
  <details><summary>Method and measurements</summary>
    <p>{escape(spec.method)}</p>
    {measurements}
    {extra}
  </details>
</section>
""")
    site = ROOT / "site"
    site.mkdir(exist_ok=True)
    name, url = CREDIT.split(" — ", 1)
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Reproducible benchmarks testing three programming myths.">
  <title>Programming Mythbusters</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="masthead">
    <div class="wrap topbar">
      <a href="./index.html" class="brand">Programming Mythbusters</a>
      <nav aria-label="Page"><a href="#verdicts">Verdicts</a><a href="#methodology">Methodology</a></nav>
    </div>
    <div class="wrap hero">
      <p class="version">BENCHMARK LAB / v0.1.0</p>
      <h1>Programming<br>Mythbusters</h1>
      <p>Three programming claims, tested with reproducible measurements.</p>
    </div>
  </header>
  <main class="wrap">
    <section id="verdicts">
      <h2>Verdicts</h2>
      <div class="overview table-scroll" tabindex="0" role="region" aria-label="Myth verdicts">
        <table>
          <thead><tr><th scope="col">Myth</th><th scope="col">Verdict</th><th scope="col">Observation</th></tr></thead>
          <tbody>{''.join(index_rows)}</tbody>
        </table>
      </div>
    </section>
    {''.join(detail_sections)}
    <section id="methodology">
      <h2>Methodology</h2>
      <p>{escape(METHODOLOGY)}</p>
      <p>Verdicts apply to the stated conditions. Confirmed means the contender wins every measured comparison.
        It depends means results are mixed. Busted means the contender wins none.</p>
    </section>
  </main>
  <footer class="wrap">{escape(name)} — <a href="{escape(url)}">{escape(url)}</a></footer>
</body>
</html>
"""
    (site / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    generate_site()
