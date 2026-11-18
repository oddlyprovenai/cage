/* Cage · Zero-data first-run onboarding & fictional Demo Mode controls.
   Pure local JS, strict CSP compliant (no inline styles, no external requests). */
(() => {
"use strict";
const M = window.Cage;
const { st, $, $$, esc, HOOKS, A, api, normalize, save, rail, render, go, toast } = M;

function isDemoActive(d) {
  if (!d) return false;
  if (d.demo_mode) return true;
  return ["projects", "accounts", "budgets", "subscriptions", "ledger", "goals", "habits"]
    .some(k => (d[k] || []).some(x => x && x.demo));
}

function isFreshZeroData(d) {
  if (!d || isDemoActive(d)) return false;
  const hasRecords = ["accounts", "budgets", "subscriptions", "ledger", "goals", "habits"]
    .some(k => (d[k] || []).length > 0);
  if (hasRecords) return false;
  const hasProjectWork = (d.projects || []).some(p => (p.tasks || []).length > 0 || (p.milestones || []).length > 0 || (p.kpis || []).length > 0);
  if (hasProjectWork) return false;
  const pf = d.portfolio || {};
  return !(pf.holdings?.length || pf.paper_trades?.length);
}

async function demoAction(action) {
  try {
    const r = await api("/api/demo", { body: { action } });
    st.data = normalize(r.data);
    st.version = r.version;
    st.updated = r.updated;
    st.proj = "all";
    rail();
    render();
    toast(action === "load"
      ? "Fictional demo workspace loaded. Click “Clear demo data” anytime."
      : "Demo data cleared. Your vault is clean and empty.");
  } catch (er) {
    toast(er.message || "Could not update demo workspace");
  }
}

function demoBanner() {
  return `<div class="card span6 demo-banner" data-noprov="demo workspace notice" role="region" aria-label="Demo workspace notice">
    <div class="row between wrap">
      <div class="demo-copy">
        <span class="badge">DEMO MODE · FICTIONAL DATA</span>
        <b>Exploring with sample records</b>
        <p class="small muted">Every item marked <b>(Demo)</b> is fictional sample data generated locally on this Mac. Real-money trading remains locked off.</p>
      </div>
      <div class="row wrap">
        <button class="btn sm acc" type="button" data-ob-demo="clear">Clear demo data</button>
      </div>
    </div>
  </div>`;
}

function welcomeCard() {
  return `<div class="card span6 ob-welcome" data-noprov="first-run onboarding checklist" role="region" aria-label="Welcome to Cage">
    <div class="row between wrap">
      <div>
        <span class="badge g">Encrypted vault ready · 127.0.0.1 only · 0 MB when closed</span>
        <h3 class="ob-title">Welcome to Cage — start with your own data or preview a sample workspace</h3>
        <p class="small muted">Nothing is preloaded or fabricated. Add only the areas you care about, connect read-only sources at your own pace, or load fictional sample data to preview every chart first.</p>
      </div>
      <button class="btn sm ghost" type="button" data-ob-dismiss="1" aria-label="Dismiss welcome card">Dismiss</button>
    </div>
    <div class="ob-grid">
      <div class="ob-step">
        <b>1 · Projects & tasks</b>
        <small class="muted">Create your first project or press <kbd>n</kbd> to add a task.</small>
        <button class="btn sm" type="button" data-ob-act="newproj">New project</button>
      </div>
      <div class="ob-step">
        <b>2 · Accounts & CSV</b>
        <small class="muted">Add a checking or savings balance, or import a bank CSV in your browser.</small>
        <button class="btn sm" type="button" data-ob-act="account">Add account</button>
      </div>
      <div class="ob-step">
        <b>3 · Read-only sources</b>
        <small class="muted">Optional IMAP mail, private iCal, Reminders, Apple Health, or offsite backups.</small>
        <button class="btn sm" type="button" data-go="conectar">Open Connect</button>
      </div>
      <div class="ob-step ob-demo-box">
        <b>Preview first?</b>
        <small class="muted">Load clearly labeled <b>(Demo)</b> sample projects, budgets, habits, and paper trades — wipe in 1 click.</small>
        <button class="btn sm acc" type="button" data-ob-demo="load">Load sample demo</button>
      </div>
    </div>
  </div>`;
}

const prevHoy = HOOKS.hoy;
HOOKS.hoy = () => {
  const d = st.data;
  let top = "";
  if (isDemoActive(d)) top = demoBanner();
  else if (isFreshZeroData(d) && !d?.settings?.onboarding_dismissed) top = welcomeCard();
  return top + prevHoy();
};

const prevAfter = HOOKS.afterRender;
HOOKS.afterRender = v => {
  prevAfter(v);
  $$("[data-ob-demo]", v).forEach(b => {
    b.onclick = () => {
      const act = b.dataset.obDemo;
      if (act === "clear" || act === "load") demoAction(act);
    };
  });
  $$("[data-ob-dismiss]", v).forEach(b => {
    b.onclick = () => {
      st.data.settings ||= {};
      st.data.settings.onboarding_dismissed = true;
      save();
      render();
    };
  });
  $$("[data-ob-act]", v).forEach(b => {
    b.onclick = () => {
      const fn = A[b.dataset.obAct];
      if (typeof fn === "function") fn();
    };
  });
  if (st.tab === "cuenta" && !$(".ob-acct-card", v)) {
    const grid = $(".grid", v);
    const active = isDemoActive(st.data);
    const canLoad = isFreshZeroData(st.data);
    if (grid && (active || canLoad)) {
      grid.insertAdjacentHTML("beforeend", `<div class="card span6 ob-acct-card" data-noprov="demo workspace settings">
        <h3>Sample demo workspace</h3>
        <div class="row between wrap">
          <p class="small muted m0">${active
            ? "Fictional (Demo) records are currently loaded in this vault. Clearing removes every demo item and keeps anything you added yourself."
            : "Your vault is empty. You can preview Cage with fictional (Demo) records and clear them with one click when ready."}</p>
          <button class="btn sm ${active ? "acc" : "ghost"}" type="button" data-ob-acct="${active ? "clear" : "load"}">${active ? "Clear demo data" : "Load sample demo"}</button>
        </div>
      </div>`);
      const btn = $("[data-ob-acct]", grid);
      if (btn) btn.onclick = () => demoAction(btn.dataset.obAcct);
    }
  }
};

M.onboarding = { isDemoActive, isFreshZeroData, demoAction };
})();
