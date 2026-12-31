import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Case {
  key: string;
  title: string;
  config: { bins: number; sample: number; support: number; lift: number };
  q: number;
  q_display: string;
  meets_target: boolean;
  claim_ids: string[];
  evidence_file: string;
  evidence_sha256: string;
}
interface Claim { id: string; text: string; label: string; evidence: string[] }

const PREFS_KEY = "sharq-cmin-inspector";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

type Child = Node | string;
function h(tag: string, attrs: Record<string, string> = {}, ...children: Child[]): HTMLElement {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  el.append(...children);
  return el;
}

const configText = (c: Case) =>
  `bins ${c.config.bins}, sample ${c.config.sample.toLocaleString("en-US")}, support ${c.config.support}, lift ${c.config.lift}`;
const verdict = (c: Case, target: string) => (c.meets_target ? `meets the ${target} target` : `below the ${target} target`);

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const claims = new Map((data.claims as unknown as Claim[]).map((c) => [c.id, c]));
  const target = data.target_display as string;
  const keys = cases.map((c) => c.key);
  const saved = readPrefs(PREFS_KEY, { selected: keys[3], compare: keys[4] });
  const state = {
    selected: keys.includes(saved.selected) ? saved.selected : keys[3],
    compare: keys.includes(saved.compare) ? saved.compare : keys[4],
  };
  const byKey = (k: string) => cases.find((c) => c.key === k)!;

  // Case list: one radio per rule set, banded like a printout listing.
  const list = h("div", { class: "case-list" });
  const fieldset = h("fieldset", { class: "printout" }, h("legend", {}, "Rule set"), list);
  for (const c of cases) {
    const input = h("input", { type: "radio", name: "case", value: c.key, id: `case-${c.key}`, "data-case": c.key }) as HTMLInputElement;
    input.addEventListener("change", () => select(c.key));
    list.append(h("label", { class: "case-row", for: input.id, "data-row": c.key }, input,
      h("span", { class: "case-name" }, h("span", { class: "case-title" }, c.title),
        h("span", { class: "case-flag" }, c.meets_target ? "meets target" : "below target")),
      h("span", { class: "case-config mono" }, configText(c)),
      h("span", { class: "case-q mono" }, `q ${c.q_display}`)));
  }

  // Selected case: its numbers and the claim records behind them.
  const selTitle = h("h3", { id: "case-title" });
  const selFacts = h("dl", { class: "pair-list facts-list" });
  const evidence = h("ol", { class: "evidence printout", "aria-label": "Claim records that include the selected rule set" });
  const evidenceBox = h("details", { class: "evidence-box" }, h("summary", {}, "Claim records that include this rule set"), evidence);
  const detail = h("section", { class: "case-detail", "aria-labelledby": "case-title" }, selTitle, selFacts, evidenceBox);

  // Comparison with a second rule set.
  const compareSelect = h("select", { id: "compare" }) as HTMLSelectElement;
  for (const c of cases) compareSelect.append(h("option", { value: c.key }, c.title));
  compareSelect.addEventListener("change", () => { state.compare = compareSelect.value; update(); });
  const compareLine = h("p", { id: "compare-line", class: "compare-line" });
  const compare = h("section", { class: "compare", "aria-labelledby": "compare-heading" },
    h("h3", { id: "compare-heading" }, "Compare two rule sets"),
    h("label", { for: "compare", class: "field-label" }, "Compare with"), compareSelect, compareLine);

  // The one measured chart: q per rule set against the target line.
  const chartRows = h("ol", { class: "chart-rows" });
  const chart = h("figure", { class: "chart", "aria-labelledby": "chart-caption" },
    h("figcaption", { id: "chart-caption" }, `Removed share q per rule set, with the ${target} target (claims C1 and C2)`),
    chartRows,
    h("p", { class: "chart-key" },
      h("span", { class: "key key-selected", "aria-hidden": "true" }), "selected  ",
      h("span", { class: "key key-compare", "aria-hidden": "true" }), "compared  ",
      h("span", { class: "key key-target", "aria-hidden": "true" }), `${target} target`));
  for (const c of cases) {
    const bar = h("span", { class: "bar", "aria-hidden": "true" });
    bar.style.setProperty("--q", String(c.q));
    chartRows.append(h("li", { class: "chart-row", "data-bar": c.key },
      h("span", { class: "chart-label" }, `${c.title}: `, h("span", { class: "mono" }, c.q_display), `, ${verdict(c, target)}`),
      h("span", { class: "track", "aria-hidden": "true" }, bar, h("span", { class: "target" }))));
  }

  // Finite playback through the 6 rule sets, user-started.
  const play = h("button", { type: "button", id: "play", class: "button" }, "Step through the 6 rule sets") as HTMLButtonElement;
  const pause = h("button", { type: "button", id: "pause", class: "button", disabled: "" }, "Pause") as HTMLButtonElement;
  const playState = h("p", { id: "playstate", class: "play-state", role: "status" }, "Playback stopped");
  let mode: "stopped" | "playing" | "paused" | "done" = "stopped";
  const playback = new Playback(cases.length, 1600, (i) => select(keys[i]), (s) => {
    mode = s;
    playState.textContent = s === "playing" ? "Playback running" : s === "paused" ? "Playback paused" : "Playback finished";
    pause.disabled = s !== "playing";
    play.textContent = s === "paused" ? "Resume" : "Step through the 6 rule sets";
  });
  play.addEventListener("click", () => {
    if (mode === "stopped" || mode === "done") playback.reset();
    playback.play();
  });
  pause.addEventListener("click", () => playback.pause());
  const reducedNote = h("p", { class: "note" }, "Motion is reduced, so playback is off; pick each rule set in the list instead.");
  const controls = h("div", { class: "playback" }, play, pause, playState, reducedNote);
  const syncMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; reducedNote.hidden = !reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  // Export with provenance.
  const exportButton = h("button", { type: "button", id: "export", class: "button primary" }, "Download case record (JSON)");
  exportButton.addEventListener("click", () => {
    const sel = byKey(state.selected);
    const cmp = state.compare === state.selected ? null : byKey(state.compare);
    const ids = [...new Set([...sel.claim_ids, ...(cmp ? cmp.claim_ids : [])])];
    downloadJson(`case-record-${sel.key}.json`, {
      kind: "sharq-cmin-case-record", target_display: target, decision: data.decision,
      case: sel, compare: cmp,
    }, data, ids);
  });
  const exportBox = h("div", { class: "export" }, exportButton,
    h("p", { class: "note" }, "Check it with ", h("code", {}, "python3 website/tools/check_export.py <file>"), "."));

  const layout = h("div", { class: "inspector" },
    h("div", { class: "inspector-main" }, fieldset, detail),
    h("div", { class: "inspector-side" }, chart, compare, controls, exportBox));
  app.replaceChildren(layout);

  function select(key: string): void {
    state.selected = key;
    update();
  }

  function update(): void {
    const sel = byKey(state.selected);
    const cmp = byKey(state.compare);
    for (const input of list.querySelectorAll<HTMLInputElement>("input[name=case]")) input.checked = input.value === sel.key;
    for (const row of list.querySelectorAll<HTMLElement>(".case-row")) row.classList.toggle("is-selected", row.dataset.row === sel.key);
    for (const row of chartRows.querySelectorAll<HTMLElement>(".chart-row")) {
      row.classList.toggle("is-selected", row.dataset.bar === sel.key);
      row.classList.toggle("is-compared", row.dataset.bar === cmp.key && cmp.key !== sel.key);
    }
    selTitle.textContent = `Selected: ${sel.title}`;
    selFacts.replaceChildren(
      h("dt", {}, "Configuration"), h("dd", { class: "mono" }, configText(sel)),
      h("dt", {}, "Removed share q"), h("dd", { id: "case-q", class: "mono" }, sel.q_display),
      h("dt", {}, `Against the ${target} target`), h("dd", {}, sel.meets_target ? "meets it" : "below it"),
      h("dt", {}, "Evidence file"), h("dd", { class: "mono path" }, sel.evidence_file),
    );
    evidence.replaceChildren(...sel.claim_ids.map((id) => {
      const c = claims.get(id)!;
      return h("li", {}, h("p", { class: "claim-head" }, h("span", { class: "mono" }, c.id), ` ${c.label}`),
        h("p", {}, c.text),
        h("p", { class: "claim-src mono" }, c.evidence.join("  ")));
    }));
    compareSelect.value = cmp.key;
    if (cmp.key === sel.key) {
      compareLine.textContent = `Both choices are ${sel.title}; pick a different rule set to compare.`;
    } else {
      const order = sel.q > cmp.q ? `${sel.title} removes the larger share.` : `${cmp.title} removes the larger share.`;
      compareLine.textContent = `${sel.title}: q ${sel.q_display}, ${verdict(sel, target)}. ${cmp.title}: q ${cmp.q_display}, ${verdict(cmp, target)}. ${order}`;
    }
    writePrefs(PREFS_KEY, state);
  }

  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no rule sets in the data");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("is-quiet");
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
