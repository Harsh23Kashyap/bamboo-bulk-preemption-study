import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Arm { preemptions: number; bulk_events: number; fatal_failures: number; fatal_at_bulk: number; value: number; nodes: number; throughput: number }
interface Seed { seed: number; arms: { "1": Arm; "4": Arm } }
interface Data extends StudyData { saved_seed: number; rate: number; seeds: Seed[] }

const PREFS_KEY = "study-089-bench";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element>(sel: string) => document.querySelector<T>(sel)!;

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

// One joined pair per fatal failure; `filled` of them in the accent (bulk arm) or all in graphite (control).
function pairRow(label: string, count: number, filled: number, kind: "control" | "bulk", shown = count): HTMLElement {
  const row = document.createElement("div");
  row.className = "pair-row";
  const name = document.createElement("p");
  name.className = "pair-label";
  name.textContent = `${label}: ${count} fatal ${count === 1 ? "failure" : "failures"}${kind === "bulk" ? `, ${filled} at a group reclaim` : ""}`;
  row.append(name);
  if (count === 0) return row;
  const perLine = 10, w = 30, h = 22;
  const lines = Math.ceil(count / perLine);
  const svg = el("svg", { viewBox: `0 0 ${perLine * w} ${lines * h}`, "aria-hidden": "true", class: "pairs" });
  for (let i = 0; i < count; i++) {
    const x = (i % perLine) * w, y = Math.floor(i / perLine) * h;
    const cls = kind === "control" ? "p-control" : i < filled ? "p-bulk" : "p-open";
    const g = el("g", { class: `pair ${cls}${i < shown ? "" : " p-hidden"}`, "data-i": i });
    g.append(el("rect", { x: x + 1, y: y + 4, width: 10, height: 10, rx: 1 }), el("rect", { x: x + 15, y: y + 4, width: 10, height: 10, rx: 1 }), el("line", { x1: x + 11, y1: y + 9, x2: x + 15, y2: y + 9 }));
    svg.append(g);
  }
  row.append(svg);
  return row;
}

function seedRows(target: HTMLElement, s: Seed, shownBulk?: number): void {
  const c = s.arms["1"], b = s.arms["4"];
  target.replaceChildren(pairRow("Control, independent preemption", c.fatal_failures, 0, "control"), pairRow("Groups of 4", b.fatal_failures, b.fatal_at_bulk, "bulk", shownBulk ?? b.fatal_failures));
}

function sheet(target: HTMLElement, s: Seed): void {
  const c = s.arms["1"], b = s.arms["4"];
  const rows: [string, string][] = [
    ["Preemptions", `${c.preemptions} control, ${b.preemptions} groups of 4`],
    ["Group reclaims", `${c.bulk_events} control, ${b.bulk_events} groups of 4`],
    ["Fatal failures", `${c.fatal_failures} control, ${b.fatal_failures} groups of 4`],
    ["At a group reclaim", `${b.fatal_at_bulk} of ${b.fatal_failures}`],
    ["Value (throughput over cost)", `${c.value.toFixed(3)} control, ${b.value.toFixed(3)} groups of 4`],
    ["Mean nodes", `${c.nodes.toFixed(2)} control, ${b.nodes.toFixed(2)} groups of 4`],
  ];
  target.replaceChildren(...rows.flatMap(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; return [dt, dd]; }));
}

function histogram(data: Data): void {
  const svg = $<SVGSVGElement>("#hist");
  const max = Math.max(...data.seeds.flatMap((s) => [s.arms["1"].fatal_failures, s.arms["4"].fatal_failures]));
  const count = (arm: "1" | "4") => { const c = new Array(max + 1).fill(0); data.seeds.forEach((s) => c[s.arms[arm].fatal_failures]++); return c as number[]; };
  const c1 = count("1"), c4 = count("4");
  const top = Math.max(...c1, ...c4);
  const W = 720, H = 300, L = 48, B = 44, T = 16, bw = (W - L - 8) / (max + 1);
  const yTop = Math.ceil(top / 50) * 50;
  const y = (v: number) => T + (H - T - B) * (1 - v / yTop);
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  for (let v = 0; v <= yTop; v += 50) {
    svg.append(el("line", { x1: L, x2: W - 8, y1: y(v), y2: y(v), class: "grid" }));
    const t = el("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end", class: "tick" }); t.textContent = String(v); svg.append(t);
  }
  for (let k = 0; k <= max; k++) {
    const x = L + k * bw;
    if (c1[k]) svg.append(el("rect", { x: x + 1, y: y(c1[k]), width: bw / 2 - 1, height: y(0) - y(c1[k]), class: "bar-control" }));
    if (c4[k]) svg.append(el("rect", { x: x + bw / 2, y: y(c4[k]), width: bw / 2 - 1, height: y(0) - y(c4[k]), class: "bar-bulk" }));
    if (k % 5 === 0) { const t = el("text", { x: x + bw / 2, y: H - B + 18, "text-anchor": "middle", class: "tick" }); t.textContent = String(k); svg.append(t); }
  }
  const xl = el("text", { x: L + (W - L) / 2, y: H - 6, "text-anchor": "middle", class: "axis" }); xl.textContent = "Fatal failures in one run"; svg.append(xl);
  const lg1 = el("text", { x: L + 4 * bw, y: T + 14, class: "axis" }); lg1.textContent = `Control: ${c1[0]} of ${data.seeds.length} runs had none`; svg.append(lg1);
  const lg4 = el("text", { x: L + 12 * bw, y: T + 40, class: "axis accent-text" }); lg4.textContent = "Groups of 4"; svg.append(lg4);
  const mode = (c: number[]) => c.indexOf(Math.max(...c));
  $("#hist-desc").textContent = `Runs per fatal-failure count, 400 seeds per arm. Control (graphite) ranges from 0 to ${c1.length - 1 - [...c1].reverse().findIndex((v) => v > 0)}, most often ${mode(c1)}. Groups of 4 (raspberry) range from ${c4.findIndex((v) => v > 0)} to ${max}, most often ${mode(c4)}.`;
}

function render(data: Data): void {
  const byId = new Map(data.seeds.map((s) => [s.seed, s]));
  const saved = byId.get(data.saved_seed)!;
  $("#saved-title").textContent = `Saved run: seed ${saved.seed}, rate ${data.rate}`;
  const savedRows = $<HTMLElement>("#saved-rows");
  seedRows(savedRows, saved);
  const bulkCount = saved.arms["4"].fatal_failures;
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), state = $<HTMLElement>("#playstate");
  const pb = new Playback(bulkCount + 1, 220, (i) => seedRows(savedRows, saved, i), (s) => { state.textContent = s; pause.disabled = s !== "playing"; });
  pause.disabled = true;
  const syncMotion = () => {
    play.hidden = pause.hidden = reducedMotion.matches;
    if (reducedMotion.matches) {
      pb.pause();
      seedRows(savedRows, saved);
      state.textContent = "done";
    }
  };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { pb.reset(); pb.play(); });
  pause.addEventListener("click", () => pb.pause());

  const seedSel = $<HTMLSelectElement>("#seed"), cmpSel = $<HTMLSelectElement>("#compare");
  for (const s of data.seeds) { seedSel.add(new Option(`Seed ${s.seed}`, String(s.seed))); cmpSel.add(new Option(`Seed ${s.seed}`, String(s.seed))); }
  const prefs = readPrefs(PREFS_KEY, { seed: data.saved_seed, compare: 2 });
  const valid = (n: unknown, d: number) => (typeof n === "number" && byId.has(n) ? n : d);
  seedSel.value = String(valid(prefs.seed, data.saved_seed));
  cmpSel.value = String(valid(prefs.compare, 2));

  const update = () => {
    const a = byId.get(Number(seedSel.value))!, b = byId.get(Number(cmpSel.value))!;
    $("#ev-title").textContent = `Seed ${a.seed}, rate ${data.rate}`;
    seedRows($("#ev-rows"), a);
    sheet($("#ev-sheet"), a);
    const d = (s: Seed) => s.arms["4"].fatal_failures - s.arms["1"].fatal_failures;
    const out = $<HTMLElement>("#compare-out");
    out.replaceChildren();
    const p = document.createElement("p");
    p.textContent = `Seed ${a.seed}: groups of 4 added ${d(a)} fatal failures over the control. Seed ${b.seed}: ${d(b)}. The mean over 400 seeds was ${data.analysis && (data.analysis as { mean_diff_fatal: number }).mean_diff_fatal.toFixed(2)}.`;
    out.append(p);
    writePrefs(PREFS_KEY, { seed: a.seed, compare: b.seed });
  };
  seedSel.addEventListener("change", update);
  cmpSel.addEventListener("change", update);
  const step = (k: number) => { const i = Math.min(data.seeds.length - 1, Math.max(0, seedSel.selectedIndex + k)); seedSel.selectedIndex = i; update(); };
  $("#prev").addEventListener("click", () => step(-1));
  $("#next").addEventListener("click", () => step(1));
  update();

  $("#export").addEventListener("click", () => {
    const pick = [Number(seedSel.value), Number(cmpSel.value)].filter((v, i, arr) => arr.indexOf(v) === i);
    const cases = pick.map((n) => { const s = byId.get(n)!; return { seed: s.seed, rate: data.rate, arms: s.arms, difference_fatal: s.arms["4"].fatal_failures - s.arms["1"].fatal_failures }; });
    downloadJson(`bamboo-bulk-case-seed-${pick.join("-")}.json`, { cases }, data, ["C1", "C3", "C5"]);
  });
  histogram(data);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seeds");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
