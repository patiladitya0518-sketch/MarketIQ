"use client";

import { useState } from "react";
import Link from "next/link";
import api, { getApiErrorMessage } from "@/lib/api";

type Metrics = {
  accuracy: number; balanced_accuracy: number; macro_f1: number;
  multiclass_brier: number; log_loss: number; coverage: number;
  selected_macro_f1: number | null;
};
type Fold = { train_end: string; test_start: string; test_end: string; models: Record<string, Metrics> };
type Result = {
  symbol: string; period: string; data_source: string; sample_rows: number;
  fold_count: number; protocol: string; summary: Record<string, Metrics>;
  folds: Fold[]; caveats: string[];
};
const names: Record<string, string> = {
  majority_baseline: "Majority-class baseline",
  ml_without_regime: "ML without regime",
  ml_with_regime: "ML with regime",
};
const pct = (n: number | null | undefined) => n == null ? "—" : (100 * n).toFixed(1) + "%";
const dec = (n: number | null | undefined) => n == null ? "—" : n.toFixed(3);

export default function ResearchPage() {
  const [symbol, setSymbol] = useState("RELIANCE");
  const [period, setPeriod] = useState("5y");
  const [abstain, setAbstain] = useState("0");
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function run() {
    if (loading) return;
    setLoading(true); setError(""); setResult(null);
    try {
      const response = await api.get<Result>(
        "/research/walk-forward/" + encodeURIComponent(symbol.trim().toUpperCase()),
        { params: { period, abstain_below: Number(abstain) }, timeout: 180000 }
      );
      setResult(response.data);
    } catch (e) { setError(getApiErrorMessage(e)); }
    finally { setLoading(false); }
  }
  function exportJson() {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = "marketiq-research-" + result.symbol + ".json";
    a.click(); URL.revokeObjectURL(url);
  }
  return <main className="min-h-screen bg-slate-950 text-slate-100 px-5 py-10">
    <div className="mx-auto max-w-6xl space-y-7">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div><p className="text-cyan-400 text-sm font-semibold">MARKETIQ X · RESEARCH LAB</p>
          <h1 className="text-3xl font-bold mt-2">Market Regime ML Evaluation</h1>
          <p className="text-slate-400 mt-2">Expanding-window, out-of-sample classification experiments on historical Indian equities.</p></div>
        <Link className="text-cyan-400 underline" href="/dashboard">Back to dashboard</Link>
      </div>
      <section className="rounded-2xl bg-slate-900 border border-slate-800 p-6">
        <div className="grid gap-4 md:grid-cols-4">
          <label className="text-sm text-slate-300">NSE stock symbol
            <input className="mt-2 w-full rounded-lg bg-slate-950 border border-slate-700 p-3 text-white" value={symbol} onChange={e => setSymbol(e.target.value)} placeholder="RELIANCE" maxLength={20}/></label>
          <label className="text-sm text-slate-300">Historical period
            <select className="mt-2 w-full rounded-lg bg-slate-950 border border-slate-700 p-3 text-white" value={period} onChange={e => setPeriod(e.target.value)}>
              <option value="2y">2 years</option><option value="5y">5 years</option>
            </select></label>
          <label className="text-sm text-slate-300">Minimum model confidence
            <select className="mt-2 w-full rounded-lg bg-slate-950 border border-slate-700 p-3 text-white" value={abstain} onChange={e => setAbstain(e.target.value)}>
              <option value="0">No abstention</option><option value="0.5">50%</option><option value="0.7">70%</option><option value="0.9">90%</option>
            </select></label>
          <button disabled={loading || !symbol.trim()} onClick={run} className="self-end rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 p-3 font-semibold">
            {loading ? "Running evaluation…" : "Run experiment"}
          </button>
        </div>
        <p className="mt-3 text-xs text-amber-300">Model confidence is uncalibrated. This research experiment does not generate investment recommendations.</p>
        {error && <p role="alert" className="mt-4 text-red-300">{error}</p>}
      </section>
      {result && <>
        <div className="flex flex-wrap justify-between items-center gap-3">
          <p className="text-slate-300">{result.symbol} · {result.sample_rows} usable observations · {result.fold_count} test folds</p>
          <button onClick={exportJson} className="rounded-lg border border-cyan-700 px-4 py-2 text-cyan-300">Export experiment JSON</button>
        </div>
        <section className="grid md:grid-cols-3 gap-4">
          {Object.entries(result.summary).map(([name, m]) => <article key={name} className="rounded-2xl bg-slate-900 border border-slate-800 p-5">
            <h2 className="font-semibold text-cyan-300">{names[name] || name}</h2>
            <p className="text-3xl font-bold mt-4">{pct(m.macro_f1)}</p><p className="text-xs text-slate-400">Macro F1</p>
            <dl className="mt-4 space-y-2 text-sm">
              <div className="flex justify-between"><dt>Balanced accuracy</dt><dd>{pct(m.balanced_accuracy)}</dd></div>
              <div className="flex justify-between"><dt>Brier score ↓</dt><dd>{dec(m.multiclass_brier)}</dd></div>
              <div className="flex justify-between"><dt>Log loss ↓</dt><dd>{dec(m.log_loss)}</dd></div>
              <div className="flex justify-between"><dt>Coverage</dt><dd>{pct(m.coverage)}</dd></div>
              <div className="flex justify-between"><dt>Selected macro F1</dt><dd>{pct(m.selected_macro_f1)}</dd></div>
            </dl>
          </article>)}
        </section>
        <section className="rounded-2xl bg-slate-900 border border-slate-800 p-5 overflow-x-auto">
          <h2 className="font-bold text-lg mb-3">Fold-by-fold results</h2>
          <table className="w-full text-sm text-left"><thead><tr className="text-slate-400 border-b border-slate-700">
            <th className="py-2">Test period</th>{Object.keys(names).map(k => <th key={k} className="p-2">{names[k]} F1</th>)}</tr></thead>
            <tbody>{result.folds.map((f, i) => <tr key={i} className="border-b border-slate-800"><td className="py-3">{f.test_start} – {f.test_end}</td>
              {Object.keys(names).map(k => <td key={k} className="p-2">{pct(f.models[k]?.macro_f1)}</td>)}</tr>)}</tbody>
          </table>
        </section>
        <section className="rounded-2xl bg-slate-900 border border-slate-800 p-5 text-sm text-slate-400">
          <p><strong>Method:</strong> {result.protocol}</p><p className="mt-2"><strong>Source:</strong> {result.data_source}</p>
          <p className="mt-2">Results are experimental classification metrics, not trading returns or verified profitability.</p>
        </section>
      </>}
    </div>
  </main>;
}
