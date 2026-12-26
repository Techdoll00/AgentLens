"""Render a self-contained sanitized HTML report."""
import argparse
import json
from html import escape
from pathlib import Path


def html(value):
    return escape(str(value), quote=True)


def pct(value):
    return "N/A" if value is None else f"{value:.1%}"


def render(report):
    candidate = report["candidate"]
    baseline = report.get("baseline", {})
    comparison = report.get("comparison", {})
    delta = comparison.get("pass_rate_delta")
    rows = []
    for name, metric in candidate["metrics"].items():
        old = baseline.get("metrics", {}).get(name, {}).get("mean")
        new = metric["mean"]
        rows.append(f"<tr><td>{html(name)}</td><td>{pct(old)}</td><td>{pct(new)}</td>"
                    f"<td>{metric['n']}</td></tr>")
    cases = []
    for row in candidate["cases"]:
        status = "PASS" if row["pass"] else "FAIL"
        reasons = "".join(f"<p><strong>{html(name)}</strong>: {html(v.get('reason') or 'No reason returned')}</p>"
                          for name, v in row["judge"].items())
        cases.append(f"""<details><summary><span class="{status.lower()}">{status}</span>
            {html(row['case_id'])} · {html(row['question'])}</summary>
            <dl><dt>Expected</dt><dd>{html(row['expected_answer'])}</dd>
            <dt>Answer</dt><dd>{html(row['answer'])}</dd>
            <dt>Relevant IDs</dt><dd>{html(row['relevant_ids'])}</dd>
            <dt>Retrieved IDs</dt><dd>{html(row['retrieved_ids'])}</dd>
            <dt>Failure signals</dt><dd>{html(row['failure_signals'])}</dd>
            <dt>Scores</dt><dd>{html(row['scores'])}</dd></dl>{reasons}</details>""")
    gate = "PASS" if report["gate"]["passed"] else "FAIL"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>AgentLens · RAG quality report</title>
<style>
*{{box-sizing:border-box}}body{{background:#f8f7f3;color:#202524;font:15px/1.6 system-ui;margin:0}}
main{{max-width:980px;margin:auto;padding:36px 22px 64px}}h1{{font-size:clamp(28px,5vw,46px);letter-spacing:-.05em;line-height:1.15}}
h2{{margin:32px 0 12px;font-size:20px}}.muted{{color:#636b65}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}}
article,details,table{{background:#fff;border:1px solid #daded6;border-radius:12px}}article{{padding:17px}}article strong{{font-size:29px;display:block}}
.pass{{color:#176847}}.fail{{color:#ad352d}}table{{width:100%;border-spacing:0;overflow:hidden;text-align:left}}td,th{{padding:10px 12px;border-bottom:1px solid #e8e9e5}}
details{{padding:13px 16px;margin:8px 0;overflow-wrap:anywhere}}summary{{cursor:pointer;font-weight:600}}dt{{font-weight:600}}dd{{margin:0 0 8px;white-space:pre-wrap}}
</style><main><p class="muted">AGENTLENS / RAG EVALUATION</p><h1>Release quality report</h1>
<p>Offline metrics or explicitly enabled model judge. Failure signals are not proven root causes.</p>
<div class="cards"><article>Release gate<strong class="{gate.lower()}">{gate}</strong></article>
<article>Candidate pass rate<strong>{pct(candidate['pass_rate'])}</strong></article>
<article>Baseline pass rate<strong>{pct(baseline.get('pass_rate'))}</strong></article>
<article>Pass-rate change<strong>{'N/A' if delta is None else f'{delta:+.1%}'}</strong></article></div>
<p class="muted">Cases: {candidate['case_count']} · Fixed: {len(comparison.get('fixes', []))} · Regressed: {len(comparison.get('regressions', []))} · Settings: {html(candidate['settings'])}</p>
<h2>Metrics</h2><table><thead><tr><th>Metric</th><th>Baseline</th><th>Candidate</th><th>Scored cases</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<h2>Case-level evidence</h2>{''.join(cases)}
<p class="muted">This file contains case texts. Share only if authorized. Exact answer matching is deliberately strict; it is not semantic accuracy.</p></main></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report")
    parser.add_argument("--out", default="rag-report.html")
    args = parser.parse_args()
    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    Path(args.out).write_text(render(report), encoding="utf-8")
    print(args.out)


if __name__ == "__main__":
    main()
