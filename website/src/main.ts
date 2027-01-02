import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Step = (number | null)[];
interface Run { file: string; sha256: string; steps: Step[] }
interface Bench { [workload: string]: { [seed: string]: { ratio: Run; absolute: Run } } }
interface Prefs { workload: string; seed: string; budget: number }

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS_KEY = "study-111-bench";
const POLICIES = ["ratio", "absolute"] as const;
const LABEL = { ratio: "Ratio score (paper)", absolute: "Absolute score (ours)" };
const SAVED = { workload: "ceb", seed: "1000", budget: 0.5 };

const budgetLabel = (b: number) => `${b.toFixed(b === 0.25 ? 2 : 1)}×`;
const fmt = (x: number | null | undefined, d = 1) => (x === null || x === undefined ? "n/a" : x.toFixed(d));
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string) => {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
};
const svgEl = (tag: string, attrs: Record<string, string | number>) => {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
};

let data: StudyData;
let bench: Bench;
let state: Prefs = { ...SAVED };
let playback: Playback | undefined;
let visibleSteps = Infinity;

function budgetLimit(workload: string, budget: number): number {
  const budgets = data.budgets as number[];
  return (data.budget_s as Record<string, number[]>)[workload][budgets.indexOf(budget)];
}

function stepAt(run: Run, limit: number): Step | null {
  let best: Step | null = null;
  for (const s of run.steps) if ((s[0] as number) <= limit) best = s;
  return best;
}

function stepRecord(s: Step | null) {
  const fields = data.step_fields as string[];
  return Object.fromEntries(fields.map((f, i) => [f, s ? s[i] : null]));
}

function caseFor(p: Prefs) {
  const pair = bench[p.workload][p.seed];
  const limit = budgetLimit(p.workload, p.budget);
  const steps = { ratio: stepAt(pair.ratio, limit), absolute: stepAt(pair.absolute, limit) };
  const tr = steps.ratio?.[1] ?? null, ta = steps.absolute?.[1] ?? null;
  const diff = tr === null || ta === null ? null : Math.round((ta - tr) * 1000) / 1000;
  return { pair, limit, steps, diff };
}

function renderReading(): void {
  const c = caseFor(SAVED);
  document.querySelector("#reading-seed")!.textContent = SAVED.seed;
  const list = document.querySelector("#reading-list")!;
  list.replaceChildren();
  const rows: [string, string][] = [
    [LABEL.ratio, `${fmt(c.steps.ratio?.[1] ?? null)} s`],
    [LABEL.absolute, `${fmt(c.steps.absolute?.[1] ?? null)} s`],
    ["Absolute minus ratio", `${c.diff !== null && c.diff > 0 ? "+" : ""}${fmt(c.diff)} s`],
  ];
  for (const [k, v] of rows) { list.append(el("dt", k), el("dd", v)); }
}

function renderTicks(): void {
  const box = document.querySelector("#ticks")!;
  box.replaceChildren(el("span", "Budget", "ticks-label"));
  for (const b of data.budgets as number[]) {
    const btn = el("button", budgetLabel(b), "tick");
    btn.type = "button";
    btn.dataset.budget = String(b);
    btn.setAttribute("aria-pressed", String(b === state.budget));
    btn.addEventListener("click", () => { state.budget = b; update(); });
    box.append(btn);
  }
}

function renderSeeds(): void {
  const sel = document.querySelector<HTMLSelectElement>("#seed")!;
  const seeds = Object.keys(bench[state.workload]).sort((a, b) => Number(a) - Number(b));
  if (!seeds.includes(state.seed)) state.seed = seeds[0];
  sel.replaceChildren(...seeds.map((s) => { const o = el("option", s); o.value = s; return o; }));
  sel.value = state.seed;
}

const compactChart = matchMedia("(max-width: 760px)");

function renderChart(): void {
  const svg = document.querySelector<SVGSVGElement>("#chart")!;
  svg.replaceChildren();
  const { pair } = caseFor(state);
  const compact = compactChart.matches;
  const W = compact ? 270 : 720, H = compact ? 265 : 360;
  const L = compact ? 53 : 72, R = compact ? 18 : 24;
  const T = compact ? 36 : 20, B = compact ? 54 : 64;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const all = [...pair.ratio.steps, ...pair.absolute.steps];
  const xMax = Math.max(...all.map((s) => s[0] as number), budgetLimit(state.workload, 1.0));
  const ys = all.map((s) => s[1] as number);
  const yMin = Math.min(...ys) * 0.96, yMax = Math.max(...ys) * 1.02;
  const x = (v: number) => L + (v / xMax) * (W - L - R);
  const y = (v: number) => T + (1 - (v - yMin) / (yMax - yMin)) * (H - T - B);
  for (let i = 0; i <= 4; i++) {
    const v = yMin + ((yMax - yMin) * i) / 4;
    svg.append(svgEl("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" }));
    const t = svgEl("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end", class: "axis" });
    t.textContent = `${Math.round(v)}`;
    svg.append(t);
  }
  const yl = svgEl("text", compact
    ? { x: L, y: 20, class: "axis" }
    : { x: 16, y: T + (H - T - B) / 2, class: "axis", transform: `rotate(-90 16 ${T + (H - T - B) / 2})`, "text-anchor": "middle" });
  yl.textContent = "total latency (s)";
  const xl = svgEl("text", { x: L + (W - L - R) / 2, y: H - 8, class: "axis", "text-anchor": "middle" });
  xl.textContent = compact ? "offline exploration budget" : "offline exploration time (s)";
  svg.append(yl, xl, svgEl("line", { x1: L, x2: W - R, y1: H - B, y2: H - B, class: "baseline" }));
  for (const b of data.budgets as number[]) {
    const bx = x(budgetLimit(state.workload, b));
    const on = b === state.budget;
    svg.append(svgEl("line", { x1: bx, x2: bx, y1: T, y2: H - B + 10, class: on ? "tick-line on" : "tick-line" }));
    const t = svgEl("text", { x: bx, y: H - B + 24, "text-anchor": "middle", class: on ? "axis tick-on" : "axis" });
    t.textContent = compact ? budgetLabel(b) : `${budgetLabel(b)} ${Math.round(budgetLimit(state.workload, b))} s`;
    svg.append(t);
  }
  for (const p of POLICIES) {
    const steps = pair[p].steps.slice(0, Math.max(1, Math.min(visibleSteps, pair[p].steps.length)));
    let d = `M${x(steps[0][0] as number)},${y(steps[0][1] as number)}`;
    for (let i = 1; i < steps.length; i++) d += ` H${x(steps[i][0] as number)} V${y(steps[i][1] as number)}`;
    svg.append(svgEl("path", { d, class: `series ${p}` }));
  }
}

function renderEvidence(): void {
  const c = caseFor(state);
  const comp = document.querySelector("#compare")!;
  comp.textContent = c.diff === null
    ? "One score has no recorded step at this budget."
    : `${state.workload.toUpperCase()} seed ${state.seed}, budget ${budgetLabel(state.budget)} (${fmt(c.limit)} s of exploration): absolute minus ratio is ${c.diff > 0 ? "+" : ""}${fmt(c.diff)} s.`;
  const arms = document.querySelector("#arms")!;
  arms.replaceChildren();
  for (const p of POLICIES) {
    const s = stepRecord(c.steps[p]);
    const card = el("div", undefined, `arm ${p}`);
    card.append(el("h4", LABEL[p]));
    const dl = el("dl", undefined, "pair-list figures");
    const rows: [string, string][] = [
      ["Total latency", `${fmt(s.total_latency_s as number | null)} s`],
      ["Exploration so far", `${fmt(s.explore_s as number | null)} s`],
      ["Model picks, last step", fmt(s.model_picks as number | null, 0)],
      ["Model timeouts, last step", fmt(s.model_timeouts as number | null, 0)],
      ["Mean picked-row latency, last step", s.picked_mean_latency_s === null ? "n/a" : `${fmt(s.picked_mean_latency_s as number)} s`],
      ["Run file", c.pair[p].file.replace("results/extension/", "")],
      ["File sha256, first 12 hex", c.pair[p].sha256.slice(0, 12)],
    ];
    for (const [k, v] of rows) dl.append(el("dt", k), el("dd", v));
    card.append(dl);
    arms.append(card);
  }
}

function update(): void {
  playback?.reset();
  visibleSteps = Infinity;
  writePrefs(PREFS_KEY, state);
  renderSeeds();
  document.querySelectorAll<HTMLButtonElement>(".tick").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.budget) === state.budget)));
  renderChart();
  renderEvidence();
}

function exportCase(): void {
  const c = caseFor(state);
  const arms = Object.fromEntries(POLICIES.map((p) => [p, { file: c.pair[p].file, sha256: c.pair[p].sha256, step: stepRecord(c.steps[p]) }]));
  downloadJson(`limeqo-case-${state.workload}-seed${state.seed}-${state.budget}x.json`,
    { kind: "seed-bench-case", workload: state.workload, seed: Number(state.seed), budget: state.budget, budget_s: c.limit, absolute_minus_ratio_s: c.diff, arms },
    data, data.bench_claim_ids as string[]);
}

function setupPlayback(): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const stateEl = document.querySelector("#playstate")!;
  const hideIfReduced = () => { const r = reducedMotion.matches; play.hidden = r; pause.hidden = r; stateEl.textContent = r ? "full curve shown" : stateEl.textContent; };
  hideIfReduced();
  reducedMotion.addEventListener("change", hideIfReduced);
  const longest = () => { const { pair } = caseFor(state); return Math.max(pair.ratio.steps.length, pair.absolute.steps.length); };
  const make = () => new Playback(longest(), 120, (i) => { visibleSteps = i + 1; renderChart(); }, (s) => { stateEl.textContent = s; });
  play.addEventListener("click", () => { if (!playback) playback = make(); playback.play(); });
  pause.addEventListener("click", () => playback?.pause());
  document.querySelector("#workload")!.addEventListener("change", () => { playback = undefined; });
  document.querySelector("#seed")!.addEventListener("change", () => { playback = undefined; });
}

function render(d: StudyData): void {
  data = d;
  bench = d.bench as Bench;
  const saved = readPrefs<Prefs>(PREFS_KEY, { ...SAVED });
  state = {
    workload: saved.workload in bench ? saved.workload : SAVED.workload,
    seed: String(saved.seed),
    budget: (d.budgets as number[]).includes(Number(saved.budget)) ? Number(saved.budget) : SAVED.budget,
  };
  const wsel = document.querySelector<HTMLSelectElement>("#workload")!;
  wsel.value = state.workload;
  wsel.onchange = () => { state.workload = wsel.value; update(); };
  const ssel = document.querySelector<HTMLSelectElement>("#seed")!;
  ssel.onchange = () => { state.seed = ssel.value; update(); };
  renderReading();
  renderTicks();
  update();
  document.querySelector("#export")!.addEventListener("click", exportCase);
  compactChart.addEventListener("change", renderChart);
  setupPlayback();
}

let rendered = false;
async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!d.bench || !d.budget_s) throw new Error("data has no bench");
    if (!rendered) { render(d); rendered = true; }
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded from the validated run files";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results not loaded";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
