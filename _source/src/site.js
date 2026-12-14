/* Somali American Partnerships — site behaviour. No dependencies. */
(function () {
  "use strict";
  var CFG = window.SAP_CONFIG || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    for (var k in (attrs || {})) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }

  /* Navigation: disclosure menus and the small-screen menu */
  var nav = $("#site-nav"), toggle = $(".nav-toggle");
  function closePanels(except) {
    $$(".nav-btn").forEach(function (b) {
      if (b !== except) { b.setAttribute("aria-expanded", "false"); $("#" + b.getAttribute("aria-controls")).hidden = true; }
    });
  }
  $$(".nav-btn").forEach(function (b) {
    b.addEventListener("click", function () {
      var open = b.getAttribute("aria-expanded") === "true";
      closePanels(b);
      b.setAttribute("aria-expanded", String(!open));
      $("#" + b.getAttribute("aria-controls")).hidden = open;
    });
  });
  function closeMenu() { if (nav) nav.classList.remove("is-open"); if (toggle) toggle.setAttribute("aria-expanded", "false"); }
  if (toggle) toggle.addEventListener("click", function () {
    var open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".nav li")) closePanels();
    if (e.target.closest(".nav a")) { closePanels(); closeMenu(); }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var open = $('.nav-btn[aria-expanded="true"]');
    if (open) { closePanels(); open.focus(); } else if (nav && nav.classList.contains("is-open")) { closeMenu(); toggle.focus(); }
  });

  /* Pathway: choose a stage, read what it involves */
  $$(".pathway").forEach(function (p) {
    var detail = $(".step-detail", p), btns = $$(".step-btn", p);
    function pick(b) {
      btns.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      detail.textContent = "";
      detail.appendChild(el("h3", null, b.getAttribute("data-title")));
      detail.appendChild(el("p", null, b.getAttribute("data-body")));
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { pick(b); }); });
    if (btns[0]) pick(btns[0]);
  });

  /* Impact ledger: figures come from data/impact.js; null means not yet verified */
  var verified = (window.SAP_IMPACT || []).some(function (m) { return m.value != null && m.value !== ""; });
  $$("[data-impact-section]").forEach(function (x) { x.hidden = !verified; });
  $$("[data-impact-empty]").forEach(function (x) { x.hidden = verified; });
  if (verified) $$("[data-impact]").forEach(function (dl) {
    (window.SAP_IMPACT || []).forEach(function (m) {
      var row = el("div"); row.appendChild(el("dt", null, m.label));
      var dd = el("dd");
      if (m.value == null || m.value === "") dd.appendChild(el("span", { "class": "pending" }, "Figure pending verification"));
      else dd.appendChild(el("span", { "class": "fig" }, String(m.value)));
      row.appendChild(dd);
      row.appendChild(el("dd", { "class": "ctx" }, m.value == null || m.value === "" ? m.definition : (m.period ? m.period + ". " : "") + (m.source || m.definition || "")));
      dl.appendChild(row);
    });
  });

  /* Publications library: entries come from data/publications.js */
  function pubItem(p) {
    var li = el("li");
    var meta = el("div", { "class": "meta" });
    meta.appendChild(el("b", null, p.type)); meta.appendChild(document.createTextNode(p.date || ""));
    if (p.topic) { meta.appendChild(el("br")); meta.appendChild(document.createTextNode(p.topic)); }
    var body = el("div"), h = el("h3", null, p.title);
    if (p.sample) h.appendChild(el("span", { "class": "tag-sample" }, "Layout sample, not a real publication"));
    body.appendChild(h); if (p.summary) body.appendChild(el("p", null, p.summary));
    var act = el("div");
    if (p.file) { var a = el("a", { "class": "more", href: p.file }, "Download" + (p.format ? " (" + p.format + ")" : "")); if (!/^https?:/.test(p.file)) a.setAttribute("download", ""); act.appendChild(a); }
    li.appendChild(meta); li.appendChild(body); li.appendChild(act);
    return li;
  }
  $$("[data-pubs]").forEach(function (box) {
    var all = (window.SAP_PUBLICATIONS || []).slice().sort(function (a, b) { return String(b.date).localeCompare(String(a.date)); });
    var limit = parseInt(box.getAttribute("data-limit") || "0", 10);
    var only = box.getAttribute("data-only");
    if (only) all = all.filter(function (p) { return p.type === only; });
    var list = el("ul", { "class": "pubs" }), status = el("p", { "class": "small", role: "status", "aria-live": "polite" });
    var q = $("[data-pub-q]", box.parentNode), ty = $("[data-pub-type]", box.parentNode), tp = $("[data-pub-topic]", box.parentNode);
    function fill(sel, key) {
      if (!sel) return; var seen = {};
      all.forEach(function (p) { if (p[key] && !seen[p[key]]) { seen[p[key]] = 1; sel.appendChild(el("option", { value: p[key] }, p[key])); } });
    }
    fill(ty, "type"); fill(tp, "topic");
    function draw() {
      var s = q ? q.value.trim().toLowerCase() : "", t = ty ? ty.value : "", o = tp ? tp.value : "";
      var rows = all.filter(function (p) {
        return (!t || p.type === t) && (!o || p.topic === o) && (!s || (p.title + " " + (p.summary || "")).toLowerCase().indexOf(s) > -1);
      });
      if (limit) rows = rows.slice(0, limit);
      list.textContent = ""; rows.forEach(function (p) { list.appendChild(pubItem(p)); });
      box.textContent = "";
      if (!all.length) { box.appendChild(el("p", { "class": "empty" }, box.getAttribute("data-empty") || "Nothing has been published here yet.")); return; }
      if (!rows.length) { box.appendChild(el("p", { "class": "empty" }, "No publications match these filters. Clear a filter to see more.")); }
      else box.appendChild(list);
      if (q) { status.textContent = rows.length + (rows.length === 1 ? " publication" : " publications") + " shown"; box.appendChild(status); }
    }
    [q, ty, tp].forEach(function (c) { if (c) c.addEventListener("input", draw); });
    draw();
  });

  /* Community data: simple accessible bar charts from data/community-data.js */
  $$("[data-datasets]").forEach(function (box) {
    var sets = window.SAP_DATASETS || [];
    if (!sets.length) { box.appendChild(el("p", { "class": "empty" }, "No datasets have been published yet. Charts appear here as SAP releases community data.")); return; }
    sets.forEach(function (d) {
      var max = Math.max.apply(null, d.rows.map(function (r) { return r.value; })) || 1;
      var fig = el("figure", { "class": "chart" });
      fig.appendChild(el("h3", null, d.title));
      if (d.summary) fig.appendChild(el("p", null, d.summary));
      var wrap = el("div", { role: "table", "aria-label": d.title });
      d.rows.forEach(function (r) {
        var row = el("div", { "class": "chart-row", role: "row" });
        row.appendChild(el("span", { role: "rowheader" }, r.label));
        var track = el("span", { "aria-hidden": "true" }), bar = el("span", { "class": "chart-bar" });
        bar.style.display = "block"; bar.style.width = (r.value / max * 100) + "%"; track.appendChild(bar);
        row.appendChild(track);
        row.appendChild(el("span", { role: "cell" }, r.value + (d.unit || "")));
        wrap.appendChild(row);
      });
      fig.appendChild(wrap);
      fig.appendChild(el("figcaption", { "class": "chart-src" }, "Source: " + d.source));
      box.appendChild(fig);
    });
  });

  /* Forms: validate, then send to the configured endpoint, or hand off to the visitor's email app */
  $$("form[data-form]").forEach(function (form) {
    var status = $(".form-status", form);
    form.setAttribute("novalidate", "");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var first = null;
      $$("input, select, textarea", form).forEach(function (f) {
        var old = f.parentNode.querySelector(".err"); if (old) old.remove();
        f.removeAttribute("aria-invalid"); f.removeAttribute("aria-describedby");
        var msg = "";
        if (f.required && !f.value.trim()) msg = "Enter " + (f.getAttribute("data-name") || "this information") + ".";
        else if (f.type === "email" && f.value && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value)) msg = "Enter an email address in the format name@example.org.";
        if (msg) {
          var id = f.id + "-err"; f.setAttribute("aria-invalid", "true"); f.setAttribute("aria-describedby", id);
          f.parentNode.appendChild(el("p", { "class": "err", id: id }, msg)); if (!first) first = f;
        }
      });
      if (first) { first.focus(); status.textContent = ""; return; }
      var subject = form.getAttribute("data-subject") || "Website inquiry", lines = [];
      $$("input, select, textarea", form).forEach(function (f) {
        if (f.value) lines.push((f.getAttribute("data-label") || f.name) + ": " + f.value);
      });
      if (CFG.formEndpoint) {
        status.textContent = "Sending…";
        fetch(CFG.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ form: form.getAttribute("data-form"), subject: subject, fields: lines }) })
          .then(function (r) { if (!r.ok) throw new Error(); form.reset(); status.textContent = "Sent. We will reply to the email address you gave."; })
          .catch(function () { status.textContent = "This did not send. Check your connection and try again, or email " + CFG.email + "."; });
      } else {
        window.location.href = "mailto:" + CFG.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
        status.textContent = "Your email app should open with this message ready to send. If it does not, email " + CFG.email + " directly.";
      }
    });
  });

  /* Single-file preview only: show one page at a time from the address hash */
  var routes = $$(".route");
  if (routes.length) {
    var go = function () {
      var h = location.hash;
      if (h && h.indexOf("#/") !== 0) return;
      var parts = h.replace("#/", "").split("/"), name = parts[0] || "index";
      var target = document.getElementById("route-" + name) || document.getElementById("route-index");
      routes.forEach(function (r) { r.hidden = r !== target; });
      document.title = target.getAttribute("data-title");
      $$(".nav [data-page]").forEach(function (a) { a.classList.toggle("is-current", a.getAttribute("data-page") === target.getAttribute("data-top")); });
      var anchor = parts[1] && document.getElementById(parts[1]);
      if (anchor) anchor.scrollIntoView(); else window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", go); go();
  }
})();
