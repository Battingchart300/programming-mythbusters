"""Build the offline HTML and SVG reports from saved benchmark samples."""

from html import escape
import json

from lab import (
    CREDIT, EXPERIMENTS, SEARCH, ROOT, comparisons, crossover,
    scoped_verdict, statistics_v2, validate_v2,
)
from lab_v2 import LABELS, STUDIES, case_label, groups, median

METHODOLOGY = (
    "Reference runs retain 30 timed samples per case after warm-up. "
    "Batch elapsed time is divided by its iteration count. Median is the "
    "middle of the normalized samples, p95 uses the nearest rank, and "
    "standard deviation uses the sample denominator N−1. The median "
    "confidence interval uses binomial order statistics at ≥95% nominal "
    "coverage assuming independent draws. Blocks and shared-host scheduling "
    "can make timing samples dependent. Every timed sample contributes."
)
LEGACY_PROTOCOL = (
    "The v0.1 harness uses Criterion flat samples after a 100 ms warm-up, "
    "and Python pytest-benchmark uses three warm-up rounds. Historical raw "
    "files are preserved. Their displayed confidence intervals are calculated "
    "from those original samples."
)
NEW_PROTOCOL = (
    "Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation "
    "sets iterations for a target batch of 1 ms, then the harness warms each case for "
    "at least 15 ms total before sampling. GC is disabled for Python timing. "
    "Cases run in blocks. Ratios compare medians."
)
CROSSOVER_NOTE = (
    "The sustained bracket starts after the last tested size at which binary "
    "failed to win and ends at the next tested size. Untested sizes remain uncertain."
)
CROSSOVER_COLUMNS = ("Lookup", "First binary win", "Sustained bracket")
HEADERS = ("Workload", "Variant", "Median", "p95", "Stddev", "95% median CI", "Speedup", "Bytes")


def spec_for(slug):
    return EXPERIMENTS[slug] if slug in EXPERIMENTS else STUDIES[slug]


def measure_groups(results):
    slug = results["slug"]
    measurements = results["measurements"]
    if slug in EXPERIMENTS:
        spec = EXPERIMENTS[slug]
        for label, baseline_id, contender_id in comparisons(slug):
            yield label, (
                (spec.baseline, measurements[baseline_id]),
                (spec.contender, measurements[contender_id]),
            )
    else:
        for (language, size, task), variants in groups(results):
            yield case_label(language, size, task), tuple(
                (LABELS[variant], item) for variant, item in variants.items()
            )


def duration(ns):
    for unit, scale in (("s", 1e9), ("ms", 1e6), ("µs", 1e3), ("ns", 1)):
        if ns >= scale or scale == 1:
            return f"{ns / scale:,.3f} {unit}"


def stats(measurement):
    summary = measurement["summary"]
    if "median_ci95_ns" in summary:
        return summary
    return statistics_v2(measurement["raw"], summary["n"])


def table_rows(results):
    for label, variants in measure_groups(results):
        baseline = median(variants[0][1])
        for method, measurement in variants:
            summary = stats(measurement)
            low, high = map(duration, summary["median_ci95_ns"])
            size = measurement.get("bytes", 0)
            yield (
                label, method, duration(summary["median_ns"]), duration(summary["p95_ns"]),
                duration(summary["stddev_ns"]), f"{low} – {high}",
                f"{baseline / summary['median_ns']:.3f}×", f"{size:,}" if size else "—",
            )


def markdown_table(columns, entries):
    def line(cells):
        return "| " + " | ".join(cells) + " |"
    return "\n".join([line(columns), line(["---"] * len(columns)), *(line(row) for row in entries)])


def write_readme(slug, results):
    spec = spec_for(slug)
    decision = results["verdict"]
    data_table = markdown_table(HEADERS, table_rows(results))
    protocol = LEGACY_PROTOCOL if slug in EXPERIMENTS else NEW_PROTOCOL
    additional = ""
    if slug == SEARCH:
        additional = "\n## Crossovers\n\n" + markdown_table(
            CROSSOVER_COLUMNS, crossover(results)
        ) + f"\n\n{CROSSOVER_NOTE}\n"
    contents = f"""# {spec.title}

## Hypothesis

{spec.title}.

## Method

{spec.method}

{protocol} {METHODOLOGY}

Reference run started at `{results['started_utc']}`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

{data_table}
{additional}
## Verdict — {decision['status']}

{decision['description']}

**Conditions.** {decision['conditions']}.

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


def tag(status):
    return status.lower().replace(" ", "-")


def badge(status):
    return f'<span class="badge {tag(status)}">{escape(status)}</span>'


def median_chart(results):
    """Draw all cases as rows with a separate linear time scale per workload."""
    shapes = []
    y = 31
    for label, variants in measure_groups(results):
        limit = max(median_case["summary"]["p95_ns"] for _, median_case in variants)
        shapes.append(f'<text x="12" y="{y}" class="chart-group">{escape(label)}</text>')
        y += 14
        for index, (method, measurement) in enumerate(variants):
            summary = measurement["summary"]
            median_ns, p95 = summary["median_ns"], summary["p95_ns"]
            width = 430 * median_ns / limit
            whisker = 235 + 430 * p95 / limit
            origin = 235
            top = y + 3
            middle = y + 10
            timing = f"{duration(median_ns)} / {duration(p95)}"
            shapes.append(
                f'<g><title>{escape(method)} median {duration(median_ns)}, p95 {duration(p95)}</title>'
                f'<text x="25" y="{y + 14}">{escape(method)}</text>'
                f'<rect class="chart-bar variant-{index}" x="{origin}" y="{top}" width="{width:.3f}" height="13"/>'
                f'<path class="chart-whisker" d="M {origin + width:.3f} {middle} H {whisker:.3f} '
                f'M {whisker:.3f} {middle - 5} v 10"/>'
                f'<text x="685" y="{y + 14}">{escape(timing)}</text></g>'
            )
            y += 21
        y += 13
    return (
        '<figure><figcaption>Bars show the median and whiskers mark p95. '
        'Each workload starts at zero and has its own time scale. Labels show median / p95.</figcaption>'
        '<div class="chart-scroll" tabindex="0" role="region" aria-label="Scrollable timing chart">'
        f'<svg role="img" aria-labelledby="chart-title" viewBox="0 0 960 {y}" '
        f'width="960" height="{y}" xmlns="http://www.w3.org/2000/svg">'
        f'<title id="chart-title">Median timings and p95 for {escape(spec_for(results["slug"]).title)}</title>'
        + "".join(shapes) + "</svg></div></figure>"
    )


def document(title, heading, content, nav):
    name, url = CREDIT.split(" — ", 1)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Programming Mythbusters reproducible benchmarks.">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="masthead">
    <div class="wrap topbar">
      <a href="./index.html" class="brand">Programming Mythbusters</a>
      <nav aria-label="Page">{nav}</nav>
    </div>
    <div class="wrap hero">{heading}</div>
  </header>
  <main class="wrap">{content}</main>
  <footer class="wrap">{escape(name)} — <a href="{escape(url)}">{escape(url)}</a></footer>
</body>
</html>
"""


def detail_page(results):
    slug = results["slug"]
    spec = spec_for(slug)
    verdict = results["verdict"]
    protocols = LEGACY_PROTOCOL if slug in EXPERIMENTS else NEW_PROTOCOL
    when = results["started_utc"]
    extra = ""
    if slug == SEARCH:
        extra = (
            '\n  <h3>Search crossovers</h3>' + html_table(
                CROSSOVER_COLUMNS, crossover(results), "Search crossover results"
            ) + f"<p>{escape(CROSSOVER_NOTE)}</p>"
        )
    heading = f'<h1 class="detail-title">{escape(spec.title)}</h1>{badge(verdict["status"])}'
    content = f"""
<section id="hypothesis"><h2>Hypothesis</h2><p>{escape(spec.title)}.</p></section>
<section id="method"><h2>Method</h2>
  <p>{escape(spec.method)}</p><p>{escape(protocols)}</p>
  <p class="run">Reference run · <time datetime="{escape(when)}">{escape(when[:10])}</time></p>
</section>
<section id="results"><h2>Results</h2>
  <p>Speedup divides the first variant median by the displayed variant median for each workload.</p>
  {median_chart(results)}{extra}
  {html_table(HEADERS, table_rows(results), "All benchmark measurements")}
</section>
<section id="verdict" class="experiment">
  <div class="experiment-heading"><h2>Verdict</h2>{badge(verdict["status"])}</div>
  <p>{escape(verdict['description'])}</p>
  <p class="conditions"><strong>Conditions</strong> {escape(verdict['conditions'])}</p>
</section>
"""
    nav = '<a href="./index.html">All myths</a><a href="#results">Results</a><a href="#verdict">Verdict</a>'
    return document(spec.title, heading, content, nav)


def index_page(results_by_slug):
    filters = (("all", "All"), ("confirmed", "CONFIRMED"), ("busted", "BUSTED"), ("it-depends", "IT DEPENDS"))
    inputs = "".join(
        f'<label for="filter-{key}"><input type="radio" name="verdict" id="filter-{key}"'
        f'{" checked" if key == "all" else ""}> {text}</label>'
        for key, text in filters
    )
    rows = []
    for slug, results in results_by_slug.items():
        spec = spec_for(slug)
        decision = results["verdict"]
        rows.append(
            f'<tr class="{tag(decision["status"])}"><th scope="row">'
            f'<a href="./{slug}.html">{escape(spec.title)}</a></th>'
            f'<td>{badge(decision["status"])}</td>'
            f'<td class="index-conditions">{escape(decision["conditions"])}</td></tr>'
        )
    heading = (
        '<p class="version">BENCHMARK LAB / v0.2.0</p>'
        '<h1>Programming<br>Mythbusters</h1>'
        f'<p>{len(rows)} programming claims tested with reproducible measurements.</p>'
    )
    content = f"""
<section id="verdicts" class="verdicts">
  <h2>Verdicts</h2>
  <fieldset class="filters"><legend>Filter by verdict</legend>{inputs}</fieldset>
  <div class="overview table-scroll" tabindex="0" role="region" aria-label="Myth verdicts">
    <table><thead><tr><th scope="col">Myth</th><th scope="col">Verdict</th><th scope="col">Conditions</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table>
  </div>
</section>
<section id="methodology"><h2>How to read the results</h2>
  <p>{escape(METHODOLOGY)}</p>
  <p>Confirmed means the claim holds in its measured scope. Busted means the study
    found evidence against the claim under its stated conditions. It depends means
    the outcome changes with inputs or execution conditions. CI benchmarks are
    indicative. A full local run is the reference for that machine.</p>
</section>
"""
    return document("Programming Mythbusters", heading, content,
                    '<a href="#verdicts">Verdicts</a><a href="#methodology">Methodology</a>')


def generate_site(allow_missing=False):
    results_by_slug = {}
    for slug in (*EXPERIMENTS, *STUDIES):
        path = ROOT / "experiments" / slug / "results.json"
        if allow_missing and not path.is_file():
            continue
        results = json.loads(path.read_text(encoding="utf-8"))
        if results["slug"] != slug or results["role"] == "quick":
            raise ValueError(f"{path} does not contain the reference run for {slug}")
        validate_v2(results)
        # v0.1 wording and verdicts are historical records. Validate the timings
        # and retain the saved verdict without silently regenerating its wording.
        if results["schema_version"] == 2 and scoped_verdict(results) != results["verdict"]:
            raise ValueError(f"{slug} verdict does not match the saved measurements")
        results_by_slug[slug] = results
    site = ROOT / "site"
    site.mkdir(exist_ok=True)
    for slug, results in results_by_slug.items():
        (site / f"{slug}.html").write_text(detail_page(results), encoding="utf-8")
    (site / "index.html").write_text(index_page(results_by_slug), encoding="utf-8")


if __name__ == "__main__":
    generate_site()
