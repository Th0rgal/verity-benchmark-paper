#!/usr/bin/env python3
"""Render paper tables from immutable benchmark/release artifacts."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def esc(value):
    repl = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(repl.get(c, c) for c in str(value))


def macro(name, value):
    return rf"\newcommand{{\{name}}}{{{value}}}" + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    bench, out = Path(args.benchmark_dir), Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    versions = {v: json.loads((bench / "benchmark-versions" / f"v{v}.json").read_text()) for v in ("0.1", "0.2", "0.3")}
    release_path = Path(__file__).resolve().parents[1] / "data" / "v0.2-leaderboard.json"
    release = json.loads(release_path.read_text())
    tasks = versions["0.3"]["tasks"]
    cases = defaultdict(list)
    for task in tasks:
        cases[task["case_id"]].append(task)
    difficulties = Counter(t["difficulty"] for t in tasks)
    proof_families = Counter(t["proof_family"] for t in tasks)
    properties = Counter(t["property_class"] for t in tasks)

    metrics = ["% Generated; do not edit.\n"]
    metrics += [
        macro("BenchmarkVersion", "0.3"), macro("BenchmarkTaskCount", len(tasks)),
        macro("BenchmarkCaseCount", len(cases)), macro("BenchmarkFamilyCount", len({t["family_id"] for t in tasks})),
        macro("BenchmarkTaskSetId", rf"\texttt{{{versions['0.3']['task_set_id'].split(':',1)[1][:12]}}}"),
        macro("BenchmarkHarnessId", rf"\texttt{{{versions['0.3']['harness_id'].split(':',1)[1][:12]}}}"),
        macro("BenchmarkEnvironmentId", rf"\texttt{{{versions['0.3']['environment_id'].split(':',1)[1][:12]}}}"),
        macro("BenchmarkGitSha", rf"\texttt{{{versions['0.3']['git_sha'][:12]}}}"),
        macro("BenchmarkEasyTasks", difficulties.get("easy", 0)), macro("BenchmarkMediumTasks", difficulties.get("medium", 0)),
        macro("BenchmarkHardTasks", difficulties.get("hard", 0)),
        macro("BenchmarkOtherDifficultyTasks", sum(n for k,n in difficulties.items() if k not in {"easy","medium","hard"})),
    ]

    row_end = r"\\"
    suite = [r"\begin{table}[t]", r"\caption{Suite growth across immutable versions.}", r"\label{tab:suite-growth}", r"\centering", r"\footnotesize", r"\begin{tabular}{lrrl}", r"\toprule", "Version & Tasks & Cases & Lean " + row_end, r"\midrule"]
    lean = {"0.1":"4.22.0", "0.2":"4.24.0", "0.3":"4.31.0"}
    for v in ("0.1","0.2","0.3"):
        d = versions[v]
        suite.append(f"v{v} & {len(d['tasks'])} & {len({t['case_id'] for t in d['tasks']})} & {lean[v]} " + row_end)
    suite += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    suite += [r"\begin{table}[t]", r"\caption{v0.3 proof-family coverage (263 tasks).}", r"\label{tab:proof-families}", r"\centering", r"\footnotesize", r"\begin{tabular}{lr}", r"\toprule", "Proof family & Tasks " + row_end, r"\midrule"]
    for name,count in proof_families.most_common(): suite.append(f"{esc(name)} & {count} " + row_end)
    suite += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    suite += [r"\begin{table}[t]", r"\caption{Most represented v0.3 property classes.}", r"\label{tab:properties}", r"\centering", r"\footnotesize", r"\begin{tabular}{lr}", r"\toprule", "Property class & Tasks " + row_end, r"\midrule"]
    for name,count in properties.most_common(8): suite.append(f"{esc(name)} & {count} " + row_end)
    suite += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]

    best = release["best_completed_cohort_per_model_family"]
    results = [r"\begin{table*}[t]", r"\caption{Published v0.2 STRAT-50 results at uniform \texttt{p4\_normal} effort. One best completed protocol is shown per model family; protocol variants remain in the release artifact.}", r"\label{tab:results}", r"\centering", r"\footnotesize", r"\begin{tabular}{rlrrrr}", r"\toprule", "Rank & Cohort & Solved & Rate & Tokens & Requests " + row_end, r"\midrule"]
    previous_solved = None
    competition_rank = 0
    for position,row in enumerate(best,1):
        if row["solved"] != previous_solved:
            competition_rank = position
            previous_solved = row["solved"]
        results.append(f"{competition_rank} & {esc(row['label'])} & {row['solved']}/50 & {row['solve_rate']*100:.0f}\\% & {row['total_tokens']:,} & {row['requests']} " + row_end)
    results += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    results += [r"\begin{table}[t]", r"\caption{Protocol effects measured on identical v0.2 tasks and budget.}", r"\label{tab:protocol}", r"\centering", r"\footnotesize", r"\begin{tabular}{lrr}", r"\toprule", "Model/protocol & Solved & Rate " + row_end, r"\midrule", "Kimi K3 Chat & 14/50 & 28\\% " + row_end, "Kimi K3 reasoning replay & 12/50 & 24\\% " + row_end, "Muse Spark Responses & 10/50 & 20\\% " + row_end, "Muse Spark Chat & 1/50 & 2\\% " + row_end, r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]

    figures = [r"\begin{figure}[t]", r"\centering", r"\begin{tikzpicture}", r"\begin{axis}[xbar,xmin=0,xmax=36,width=.82\columnwidth,height=2.25in,ytick=data,y dir=reverse,xlabel={solve rate (\%)},nodes near coords,nodes near coords align={horizontal},every node near coord/.append style={font=\scriptsize},tick label style={font=\scriptsize},label style={font=\scriptsize},bar width=4pt,axis x line*=bottom,axis y line*=left,enlarge y limits=0.08,yticklabels={" + ",".join(esc(r["label"].replace(" Chat Completions","").replace(" Responses minimal"," Resp.")) for r in best) + r"}]", r"\addplot[fill=black!65,draw=black!65] coordinates {" + " ".join(f"({r['solve_rate']*100:.0f},{i})" for i,r in enumerate(best)) + r"};", r"\end{axis}", r"\end{tikzpicture}", r"\caption{Observed solve rates on the frozen v0.2 STRAT-50 panel. These are direct panel rates, not FULL-240 estimates.}", r"\label{fig:leaderboard}", r"\end{figure}"]

    (out/"metrics.tex").write_text("".join(metrics))
    (out/"suite_tables.tex").write_text("\n".join(suite)+"\n")
    (out/"result_tables.tex").write_text("\n".join(results)+"\n")
    (out/"result_figures.tex").write_text("\n".join(figures)+"\n")
    (out/"snapshot.json").write_text(json.dumps({"suite": {v:{"tasks":len(d["tasks"]),"cases":len({t["case_id"] for t in d["tasks"]}),"git_sha":d["git_sha"]} for v,d in versions.items()}, "v0.2_release": release}, indent=2)+"\n")

if __name__ == "__main__": main()
