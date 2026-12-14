"use strict";

// CampusDB frontend. Plain JavaScript, no build step.
// Every value from the API is inserted with textContent (through h()), never innerHTML,
// so a project name such as <script> is shown as text and never runs.

const CATEGORIES = ["Systems", "Machine Learning", "Web Development", "Mobile Development", "Cybersecurity", "Other"];
const STATUSES = ["Planned", "In Progress", "Completed"];

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") el.className = value;
    else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key === "style") el.setAttribute("style", value);
    else el.setAttribute(key, value === true ? "" : String(value));
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

class ApiError extends Error {
  constructor(status, body) {
    super((body && (body.message || detailText(body.detail))) || `HTTP ${status}`);
    this.status = status;
    this.body = body || {};
  }
}

function detailText(detail) {
  if (!detail) return "";
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => `${(d.loc || []).filter((p) => p !== "body").join(".")}: ${d.msg}`).join("; ");
  }
  return JSON.stringify(detail);
}

async function api(path, options = {}) {
  const init = { method: options.method || "GET", headers: {} };
  if (options.body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(options.body);
  }
  let response;
  try {
    response = await fetch(`/api${path}`, init);
  } catch {
    throw new ApiError(0, { error: "offline", message: "The CampusDB backend does not answer. Is 'uv run fastapi dev app/main.py' still running?" });
  }
  if (response.status === 204) return null;
  let body = null;
  try { body = await response.json(); } catch { body = null; }
  if (!response.ok) throw new ApiError(response.status, body);
  return body;
}

// Returns {data} or {error}, so a page can show the parts that work and lock the rest.
async function attempt(path) {
  try { return { data: await api(path) }; } catch (error) { return { error }; }
}

function toast(message) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove("show"), 4000);
}

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

function statusPill(status) {
  const kind = { Completed: "ok", "In Progress": "warn", Planned: "" }[status] ?? "";
  return h("span", { class: `pill ${kind}` }, status);
}

// The card shown when a feature needs an exercise, or the database is not ready.
function problemCard(error, what) {
  const body = error.body || {};
  if (body.error === "exercise_incomplete") {
    return h("div", { class: "card locked-card" },
      h("h3", {}, `Locked: ${what}`),
      h("p", {}, `Complete ${body.exercise}${body.title ? ` (${body.title})` : ""} to unlock this.`),
      body.file ? h("p", { class: "muted" }, "Edit ", h("code", {}, body.function && body.function !== "-" ? `${body.function} in ${body.file}` : body.file)) : null,
      body.docs ? h("p", { class: "muted" }, "Guide: ", h("code", {}, body.docs)) : null,
      h("p", {}, h("a", { href: "#progress" }, "Open Workshop Progress")));
  }
  const title = {
    database_unavailable: "The database is not reachable",
    schema_missing: "The tables are not ready",
    offline: "The backend is not reachable",
    sql_error: "A query failed",
  }[body.error] || `Could not load ${what}`;
  return h("div", { class: "card" },
    h("h3", { class: "status-failed" }, title),
    h("p", {}, error.message),
    body.error === "database_unavailable" ? h("p", {}, h("a", { href: "#environment" }, "Open Environment Status")) : null);
}

function bars(rows, labelKey, valueKey = "total") {
  const max = Math.max(1, ...rows.map((row) => Number(row[valueKey]) || 0));
  if (!rows.length) return h("p", { class: "muted" }, "No data yet.");
  return h("div", { class: "bars" }, rows.map((row) => {
    const value = Number(row[valueKey]) || 0;
    return h("div", { class: "bar-row" },
      h("span", {}, row[labelKey]),
      h("div", { class: "bar-track", role: "img", "aria-label": `${row[labelKey]}: ${value}` },
        h("div", { class: "bar-fill", style: `width:${(100 * value) / max}%` })),
      h("span", { class: "count" }, value));
  }));
}

function select(name, options, value, emptyLabel) {
  return h("select", { name, id: name },
    emptyLabel !== undefined ? h("option", { value: "" }, emptyLabel) : null,
    options.map((option) => h("option", { value: option, selected: option === value }, option)));
}

function field(label, control) {
  return h("div", { class: "field" }, h("label", { for: control.id || control.name }, label), control);
}

// ---------------------------------------------------------------------------
// Dialog
// ---------------------------------------------------------------------------

function openDialog({ title, body, submitLabel = "Save", onSubmit }) {
  const dialog = document.getElementById("dialog");
  const form = document.getElementById("dialog-form");
  const errorBox = document.getElementById("dialog-error");
  document.getElementById("dialog-title").textContent = title;
  document.getElementById("dialog-body").replaceChildren(body);
  document.getElementById("dialog-submit").textContent = submitLabel;
  errorBox.textContent = "";
  form.onsubmit = async (event) => {
    event.preventDefault();
    errorBox.textContent = "";
    const submit = document.getElementById("dialog-submit");
    submit.disabled = true;
    try {
      await onSubmit(new FormData(form));
      dialog.close();
    } catch (error) {
      errorBox.textContent = error.message;
    } finally {
      submit.disabled = false;
    }
  };
  document.getElementById("dialog-cancel").onclick = () => dialog.close();
  dialog.showModal();
}

function textOrNull(form, key) {
  const value = (form.get(key) || "").toString().trim();
  return value === "" ? null : value;
}

function listFrom(form, key) {
  return (form.get(key) || "").toString().split(",").map((item) => item.trim()).filter(Boolean);
}

// ---------------------------------------------------------------------------
// Pages
// ---------------------------------------------------------------------------

const pages = {};

pages.overview = async (root) => {
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Overview"), h("p", { class: "muted" }, "Student projects at a glance."))));
  const [analytics, recent, progress] = await Promise.all([
    attempt("/analytics"), attempt("/projects?limit=5"), attempt("/exercises")]);

  if (analytics.data) {
    const o = analytics.data.overview || {};
    const statuses = Object.fromEntries((analytics.data.by_status || []).map((row) => [row.status, row.total]));
    root.append(h("div", { class: "tiles" },
      tile(o.total ?? 0, "Projects"),
      tile(statuses["In Progress"] ?? 0, "In progress"),
      tile(o.completed ?? 0, "Completed"),
      tile(`${o.completion_rate ?? 0}%`, "Completion rate")));
  } else {
    root.append(problemCard(analytics.error, "the dashboard tiles"));
  }

  const grid = h("div", { class: "grid" });
  root.append(grid);
  if (recent.data) {
    grid.append(h("div", { class: "card" }, h("h2", {}, "Newest projects"),
      recent.data.length
        ? h("ul", { class: "checklist" }, recent.data.map((p) => h("li", {}, statusPill(p.status), h("span", {}, p.name))))
        : h("p", { class: "muted" }, "No projects yet. Run: uv run python scripts/seed.py")));
  } else {
    grid.append(problemCard(recent.error, "the project list"));
  }
  if (progress.data) {
    const next = progress.data.exercises.find((e) => e.status !== "done" && !e.optional);
    grid.append(h("div", { class: "card" }, h("h2", {}, "Workshop"),
      h("p", {}, `${progress.data.core_done} of ${progress.data.core_total} core exercises done.`),
      h("div", { class: "progress-bar" }, h("div", { style: `width:${progress.data.percent}%` })),
      next ? h("p", {}, "Next: ", h("strong", {}, `${next.id} ${next.title}`)) : h("p", { class: "status-done" }, "All core exercises are done."),
      h("a", { href: "#progress" }, "Open Workshop Progress")));
  }
};

function tile(value, label) {
  return h("div", { class: "tile" }, h("div", { class: "value" }, value), h("div", { class: "label" }, label));
}

pages.projects = async (root) => {
  const state = pages.projects.state || (pages.projects.state = { q: "", category: "", status: "", tech: "" });
  const newButton = h("button", { type: "button", onclick: () => projectDialog() }, "New project");
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Projects"), h("p", { class: "muted" }, "Create, search, edit and delete projects.")),
    newButton));

  const search = h("input", { type: "search", name: "q", placeholder: "Search names and descriptions", value: state.q, "aria-label": "Search" });
  const category = select("filter-category", CATEGORIES, state.category, "All categories");
  const status = select("filter-status", STATUSES, state.status, "All statuses");
  const tech = h("input", { type: "text", name: "tech", placeholder: "Technology, e.g. Python", value: state.tech, "aria-label": "Technology" });
  const form = h("form", { class: "toolbar", onsubmit: (event) => { event.preventDefault(); apply(); } },
    search, category, status, tech, h("button", { type: "submit" }, "Search"),
    h("button", { type: "button", class: "ghost", onclick: () => { Object.assign(state, { q: "", category: "", status: "", tech: "" }); render(); } }, "Clear"));
  const results = h("div", {});
  root.append(form, results);

  function apply() {
    Object.assign(state, { q: search.value.trim(), category: category.value, status: status.value, tech: tech.value.trim() });
    loadTable();
  }

  async function loadTable() {
    results.replaceChildren(h("p", { class: "muted" }, "Loading…"));
    let path;
    if (state.tech) path = `/projects/by-technology?tech=${encodeURIComponent(state.tech)}`;
    else {
      const params = new URLSearchParams();
      if (state.q) params.set("q", state.q);
      if (state.category) params.set("category", state.category);
      if (state.status) params.set("status", state.status);
      path = `/projects${params.size ? `?${params}` : ""}`;
    }
    const [list, owners] = await Promise.all([attempt(path), attempt("/projects/owners")]);
    if (list.error) {
      results.replaceChildren(problemCard(list.error, state.tech ? "the technology filter" : (state.q || state.category || state.status) ? "search" : "the project list"));
      return;
    }
    const ownerNames = new Map((owners.data || []).map((row) => [row.id, row.owner_name]));
    if (!list.data.length) {
      results.replaceChildren(h("div", { class: "card" }, h("p", { class: "muted" }, "No projects match.")));
      return;
    }
    results.replaceChildren(h("div", { class: "card table-wrap" }, h("table", {},
      h("thead", {}, h("tr", {}, ["Name", "Category", "Status", "Owner", "Technologies", "Created", ""].map((c) => h("th", {}, c)))),
      h("tbody", {}, list.data.map((p) => h("tr", {},
        h("td", {}, h("strong", {}, p.name), p.description ? h("div", { class: "muted" }, p.description) : null),
        h("td", {}, p.category),
        h("td", {}, statusPill(p.status)),
        h("td", {}, ownerNames.get(p.id) || (owners.error ? h("span", { class: "muted", title: "Needs E11" }, "—") : "")),
        h("td", {}, ((p.metadata && p.metadata.technologies) || []).map((t) => h("span", { class: "tag" }, t))),
        h("td", {}, formatDate(p.created_at)),
        h("td", { class: "actions" },
          h("button", { type: "button", class: "ghost small", onclick: () => projectDialog(p) }, "Edit"), " ",
          h("button", { type: "button", class: "danger small", onclick: () => deleteProject(p) }, "Delete"))))))));
  }

  function render() { navigate(); }
  loadTable();
};

async function projectDialog(project) {
  const editing = Boolean(project);
  const p = project || { name: "", description: "", category: "Other", status: "Planned", metadata: {} };
  const meta = p.metadata || {};
  const students = await attempt("/students");
  const ownerSelect = h("select", { name: "owner_id", id: "owner_id" },
    h("option", { value: "" }, students.data ? "No owner" : "Owners need E11"),
    (students.data || []).map((s) => h("option", { value: s.id, selected: s.id === p.owner_id }, s.full_name)));
  if (!students.data) ownerSelect.disabled = true;
  const body = h("div", {},
    field("Name", h("input", { name: "name", id: "name", required: true, minlength: 3, maxlength: 120, value: p.name })),
    field("Description", h("textarea", { name: "description", id: "description", maxlength: 2000 }, p.description || "")),
    field("Category", select("category", CATEGORIES, p.category)),
    field("Status", select("status", STATUSES, p.status)),
    field("Owner", ownerSelect),
    field("Technologies (comma separated, needs E12)", h("input", { name: "technologies", id: "technologies", value: (meta.technologies || []).join(", ") })),
    field("GitHub link (optional)", h("input", { name: "github", id: "github", type: "url", value: meta.github || "" })));
  openDialog({
    title: editing ? `Edit ${p.name}` : "New project",
    body,
    submitLabel: editing ? "Save changes" : "Create project",
    onSubmit: async (form) => {
      const payload = {
        name: textOrNull(form, "name"),
        description: (form.get("description") || "").toString(),
        category: form.get("category"),
        status: form.get("status"),
      };
      if (students.data) payload.owner_id = textOrNull(form, "owner_id") ? Number(form.get("owner_id")) : null;
      const technologies = listFrom(form, "technologies");
      const github = textOrNull(form, "github");
      if (technologies.length || github || (editing && (meta.technologies || []).length)) {
        payload.metadata = { technologies, github, tags: meta.tags || [] };
      }
      if (!editing && payload.owner_id === null) delete payload.owner_id;
      try {
        if (editing) await api(`/projects/${p.id}`, { method: "PATCH", body: payload });
        else await api("/projects", { method: "POST", body: payload });
      } catch (error) {
        if (error.body.error === "exercise_incomplete") throw new Error(`Complete ${error.body.exercise} (${error.body.title}) first: ${error.body.function} in ${error.body.file}.`);
        throw error;
      }
      toast(editing ? "Project saved." : "Project created.");
      navigate();
    },
  });
}

function deleteProject(project) {
  openDialog({
    title: "Delete project?",
    body: h("p", {}, "This deletes ", h("strong", {}, project.name), ". You cannot undo it."),
    submitLabel: "Delete",
    onSubmit: async () => {
      try {
        await api(`/projects/${project.id}`, { method: "DELETE" });
      } catch (error) {
        if (error.body.error === "exercise_incomplete") throw new Error(`Complete ${error.body.exercise} first: ${error.body.function} in ${error.body.file}.`);
        throw error;
      }
      toast("Project deleted.");
      navigate();
    },
  });
}

pages.students = async (root) => {
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Students"), h("p", { class: "muted" }, "Students and the projects they own.")),
    h("div", { class: "toolbar" },
      h("button", { type: "button", class: "ghost", onclick: studentDialog }, "Add student"),
      h("button", { type: "button", onclick: studentWithProjectDialog }, "Student with first project"))));
  const list = await attempt("/students");
  if (list.error) { root.append(problemCard(list.error, "the student list")); return; }
  if (!list.data.length) { root.append(h("div", { class: "card" }, h("p", { class: "muted" }, "No students yet. Run: uv run python scripts/seed.py"))); return; }
  root.append(h("div", { class: "card table-wrap" }, h("table", {},
    h("thead", {}, h("tr", {}, ["Name", "Email", "Branch", "Year", "Projects"].map((c) => h("th", {}, c)))),
    h("tbody", {}, list.data.map((s) => h("tr", {},
      h("td", {}, s.full_name), h("td", {}, s.email), h("td", {}, s.branch), h("td", {}, s.year),
      h("td", {}, s.project_count ? s.project_count : h("span", { class: "muted" }, "0"))))))));
};

function studentFields() {
  return [
    field("Full name", h("input", { name: "full_name", id: "full_name", required: true, minlength: 2, maxlength: 100 })),
    field("Email", h("input", { name: "email", id: "email", type: "email", required: true })),
    field("Branch", h("input", { name: "branch", id: "branch", required: true, placeholder: "CSE" })),
    field("Year", h("input", { name: "year", id: "year", type: "number", min: 1, max: 5, value: 1, required: true })),
  ];
}

function studentFrom(form) {
  return { full_name: textOrNull(form, "full_name"), email: textOrNull(form, "email"), branch: textOrNull(form, "branch"), year: Number(form.get("year")) };
}

function studentDialog() {
  openDialog({
    title: "Add student",
    body: h("div", {}, studentFields()),
    submitLabel: "Add student",
    onSubmit: async (form) => {
      await api("/students", { method: "POST", body: studentFrom(form) });
      toast("Student added.");
      navigate();
    },
  });
}

function studentWithProjectDialog() {
  openDialog({
    title: "Student with first project",
    body: h("div", {},
      h("p", { class: "muted" }, "Both are saved together, or neither is (exercise E14)."),
      studentFields(),
      field("Project name", h("input", { name: "project_name", id: "project_name", required: true, minlength: 3 })),
      field("Project category", select("project_category", CATEGORIES, "Other"))),
    submitLabel: "Save both",
    onSubmit: async (form) => {
      await api("/students/with-project", { method: "POST", body: {
        student: studentFrom(form),
        project: { name: textOrNull(form, "project_name"), category: form.get("project_category") },
      } });
      toast("Student and project saved.");
      navigate();
    },
  });
}

pages.analytics = async (root) => {
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Analytics"), h("p", { class: "muted" }, "Aggregate queries: COUNT, GROUP BY, FILTER, AVG."))));
  const [analytics, technologies] = await Promise.all([attempt("/analytics"), attempt("/analytics/technologies")]);
  if (analytics.data) {
    const o = analytics.data.overview;
    root.append(h("div", { class: "tiles" },
      tile(o.total, "Projects"), tile(o.completed, "Completed"), tile(`${o.completion_rate ?? 0}%`, "Completion rate")));
    root.append(h("div", { class: "grid" },
      h("div", { class: "card" }, h("h2", {}, "Projects by category"), bars(analytics.data.by_category, "category")),
      h("div", { class: "card" }, h("h2", {}, "Projects by status"), bars(analytics.data.by_status, "status"))));
  } else {
    root.append(problemCard(analytics.error, "the analytics"));
  }
  root.append(h("div", { style: "height:1rem" }));
  if (technologies.data) {
    root.append(h("div", { class: "card" }, h("h2", {}, "Most used technologies"), bars(technologies.data, "technology")));
  } else {
    const error = technologies.error;
    if (error.body.error === "schema_missing") {
      error.body = { error: "exercise_incomplete", exercise: "E12", title: "JSONB metadata", file: "sql/migrations/012_metadata.sql", function: "metadata column", docs: "docs/exercises/E12-jsonb.md" };
    }
    root.append(problemCard(error, "technologies"));
  }
};

pages.playground = async (root) => {
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Database Playground"),
      h("p", { class: "muted" }, "Compare database families. Only PostgreSQL is required; start the others when you want to try them."))));
  const catalog = await attempt("/playground");
  if (catalog.error) { root.append(problemCard(catalog.error, "the playground")); return; }
  root.append(h("div", { class: "grid" }, catalog.data.map((db) => h("div", { class: "card" },
    h("div", { style: "display:flex;justify-content:space-between;gap:0.5rem;align-items:baseline" },
      h("h2", {}, db.name),
      db.port ? h("span", { class: `pill ${db.running ? "ok" : ""}` }, db.running ? "running" : "stopped") : null),
    h("p", { class: "muted" }, `${db.family}${db.required ? " · required" : " · optional"}`),
    h("p", {}, db.description),
    h("p", {}, h("strong", {}, "Use it for: "), db.use_when),
    h("p", {}, h("strong", {}, "Avoid it for: "), db.avoid_when),
    h("pre", {}, db.example),
    h("details", {}, h("summary", {}, "Commands"),
      h("p", {}, "Start:"), h("pre", {}, db.start),
      h("p", {}, "Connect:"), h("pre", {}, db.connect),
      h("p", {}, "Try the demo:"), h("pre", {}, db.try),
      h("p", { class: "muted" }, "Guide: ", h("code", {}, db.docs)))))));
};

pages.progress = async (root) => {
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Workshop Progress"),
      h("p", { class: "muted" }, "Each check runs inside a transaction that is rolled back, so checks never change your data.")),
    h("button", { type: "button", class: "ghost", onclick: () => navigate() }, "Check all again")));
  const progress = await attempt("/exercises");
  if (progress.error) { root.append(problemCard(progress.error, "the exercise list")); return; }
  const p = progress.data;
  root.append(h("div", { class: "card" },
    h("h2", {}, `${p.core_done} of ${p.core_total} core exercises done`),
    h("div", { class: "progress-bar" }, h("div", { style: `width:${p.percent}%` })),
    h("p", { class: "muted" }, "E14, E15 and E16 are optional extensions.")));
  for (const exercise of p.exercises) root.append(exerciseCard(exercise));
};

const STATUS_LABEL = { done: "Done", failed: "Not right yet", blocked: "Waiting", pending: "To do" };

function exerciseCard(e) {
  const statusLine = h("p", { class: `status-${e.status}` }, h("strong", {}, `${STATUS_LABEL[e.status] || e.status}: `), e.message);
  const verify = h("button", { type: "button", class: "small", onclick: async () => {
    verify.disabled = true;
    try {
      const result = await api(`/exercises/${e.id}/verify`, { method: "POST" });
      Object.assign(e, result);
      card.replaceWith(exerciseCard(e));
      toast(`${e.id}: ${STATUS_LABEL[result.status]}`);
    } catch (error) {
      toast(error.message);
      verify.disabled = false;
    }
  } }, "Verify");
  const card = h("div", { class: "card exercise" },
    h("div", { class: "id" }, e.id),
    h("div", {},
      h("h3", {}, e.title, e.optional ? h("span", { class: "pill", style: "margin-left:0.5rem" }, "optional") : null),
      h("p", {}, e.objective),
      statusLine,
      h("details", {}, h("summary", {}, "Details and hints"),
        h("p", {}, h("strong", {}, "Concept: "), e.concept),
        h("p", {}, h("strong", {}, "Edit: "), h("code", {}, e.function !== "-" ? `${e.function} in ${e.file}` : e.file)),
        h("p", {}, h("strong", {}, "Expected: "), e.expected),
        h("p", {}, h("strong", {}, "Unlocks: "), e.unlocks),
        h("p", {}, h("strong", {}, "Hints, one at a time:")),
        hintList(e.hints),
        h("p", {}, h("strong", {}, "Check from a terminal: ")), h("pre", {}, e.verify_command),
        h("p", { class: "muted" }, "Guide: ", h("code", {}, e.docs)))),
    h("div", {}, h("span", { class: `pill ${{ done: "ok", failed: "bad", blocked: "warn" }[e.status] || ""}` }, STATUS_LABEL[e.status]), h("div", { style: "height:0.5rem" }), verify));
  return card;
}

function hintList(hints) {
  const list = h("ol", {});
  let shown = 0;
  const more = h("button", { type: "button", class: "ghost small", onclick: () => {
    list.append(h("li", {}, hints[shown]));
    shown += 1;
    if (shown >= hints.length) more.remove();
    else more.textContent = `Show hint ${shown + 1} of ${hints.length}`;
  } }, `Show hint 1 of ${hints.length}`);
  return h("div", {}, list, hints.length ? more : null);
}

pages.environment = async (root) => {
  root.append(h("div", { class: "page-head" },
    h("div", {}, h("h1", {}, "Environment Status"), h("p", { class: "muted" }, "What the backend can see. Passwords are never shown.")),
    h("button", { type: "button", class: "ghost", onclick: () => navigate() }, "Check again")));
  const env = await attempt("/environment");
  if (env.error) { root.append(problemCard(env.error, "the environment")); return; }
  const e = env.data;
  const row = (ok, label, detail, kind) => h("li", {},
    h("span", { class: `mark status-${ok ? "done" : kind || "failed"}` }, ok ? "✓" : "✗"),
    h("span", {}, h("strong", {}, label), detail ? h("span", { class: "muted" }, ` — ${detail}`) : null));
  const db = e.database;
  const dbOk = db.database === "connected";
  const schema = e.schema && !e.schema.error ? e.schema : null;
  root.append(h("div", { class: "grid" },
    h("div", { class: "card" }, h("h2", {}, "Backend"), h("ul", { class: "checklist" },
      row(e.python_ok, `Python ${e.python}`, e.python_ok ? "" : "CampusDB needs Python 3.12"),
      row(e.env_file, ".env file", e.env_file ? "found" : "missing: copy .env.example to .env"),
      row(dbOk, `PostgreSQL (${db.target})`, db.message || "connected", db.database === "unverified" ? "blocked" : "failed"))),
    h("div", { class: "card" }, h("h2", {}, "Schema"), schema ? h("ul", { class: "checklist" },
      row(schema.projects_table, "projects table", schema.projects_table ? `${schema.row_counts.projects ?? 0} rows` : "E04", "pending"),
      row(schema.students_table && schema.owner_column, "students and owner_id", schema.students_table ? `${schema.row_counts.students ?? 0} students` : "E11", "pending"),
      row(schema.metadata_column, "metadata JSONB column", schema.metadata_column ? "" : "E12", "pending"),
      row(schema.large_table, "projects_large", schema.large_table ? `${(schema.row_counts.projects_large ?? 0).toLocaleString()} rows` : "E15, optional", "pending"))
      : h("p", { class: "muted" }, e.schema && e.schema.error ? e.schema.error : "Connect to PostgreSQL first.")),
    h("div", { class: "card" }, h("h2", {}, "Services"), h("ul", { class: "checklist" },
      e.services.map((s) => row(s.running, s.name, `127.0.0.1:${s.port} ${s.running ? "answers" : "not running"}`, "pending")))),
    h("div", { class: "card" }, h("h2", {}, "Docker checks"),
      Object.keys(e.docker).length
        ? h("ul", { class: "checklist" }, Object.entries(e.docker).map(([id, r]) => row(r.passed, id, r.message)))
        : h("p", { class: "muted" }, "The backend does not talk to Docker. Run: uv run python scripts/doctor.py"))));
  root.append(h("p", { class: "muted" }, `Checked at ${new Date(e.checked_at).toLocaleTimeString()}.`));
};

// ---------------------------------------------------------------------------
// Router, header and theme
// ---------------------------------------------------------------------------

async function navigate() {
  const name = (location.hash || "#overview").slice(1);
  const page = pages[name] ? name : "overview";
  for (const link of document.querySelectorAll(".sidebar a")) {
    link.classList.toggle("active", link.getAttribute("href") === `#${page}`);
    if (link.getAttribute("href") === `#${page}`) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  const root = document.getElementById("page");
  const fresh = h("div", {});
  root.replaceChildren(fresh);
  try {
    await pages[page](fresh);
  } catch (error) {
    fresh.append(problemCard(error, "this page"));
  }
  refreshStatus();
}

async function refreshStatus() {
  const pill = document.getElementById("db-status");
  try {
    const health = await api("/health");
    const label = { connected: "Database connected", unverified: "Database: finish E03", unavailable: "Database unavailable" }[health.database];
    pill.textContent = label || health.database;
    pill.className = `pill ${{ connected: "ok", unverified: "warn", unavailable: "bad" }[health.database] || ""}`;
    pill.title = health.message || health.target || "";
  } catch (error) {
    pill.textContent = "Backend offline";
    pill.className = "pill bad";
    pill.title = error.message;
  }
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("campusdb-theme", theme);
  document.getElementById("theme-toggle").textContent = theme === "dark" ? "Light theme" : "Dark theme";
}

document.getElementById("theme-toggle").addEventListener("click", () => {
  setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
});
setTheme(document.documentElement.dataset.theme || "light");
window.addEventListener("hashchange", navigate);
navigate();
