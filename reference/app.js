(function () {
  "use strict";
  var DATA = null;
  var ROW_COLORS = ["#1c7ed6", "#f03e3e", "#2f9e44", "#f59f00", "#7048e8", "#0ca678"];
  var state = { sort: "default", hidden: {}, theme: "light" };

  function el(id) { return document.getElementById(id); }
  function svgEl(tag, attrs) {
    var e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    return e;
  }

  function gradeOf(v) {
    var g = DATA.grades;
    for (var i = 0; i < g.length; i++) { if (v >= g[i][0] && v <= g[i][1]) { return g[i]; } }
    return g[g.length - 1];
  }

  function shownRows() {
    var rows = DATA.rows.filter(function (r, i) { return !state.hidden[r.name]; });
    if (state.sort === "avg_desc") {
      rows.sort(function (a, b) { return avg(b) - avg(a); });
    } else if (state.sort === "avg_asc") {
      rows.sort(function (a, b) { return avg(a) - avg(b); });
    }
    return rows;
  }
  function avg(r) { return r.values.reduce(function (s, v) { return s + v; }, 0) / r.values.length; }

  function renderFilters() {
    var box = el("filters");
    box.innerHTML = "";
    DATA.rows.forEach(function (r) {
      var lab = document.createElement("label");
      var cb = document.createElement("input");
      cb.type = "checkbox"; cb.checked = !state.hidden[r.name];
      cb.setAttribute("data-row", r.name);
      cb.addEventListener("change", function () {
        if (this.checked) { delete state.hidden[r.name]; } else { state.hidden[r.name] = true; }
        render();
      });
      lab.appendChild(cb);
      lab.appendChild(document.createTextNode(r.name));
      box.appendChild(lab);
    });
  }

  function renderLegend() {
    var box = el("legend");
    box.innerHTML = "";
    DATA.grades.forEach(function (g) {
      var d = document.createElement("span");
      d.className = "lg";
      d.setAttribute("data-grade", g[2]);
      d.innerHTML = "<i style='background:" + g[3] + "'></i>" + g[2] + " " + g[0] + "~" + g[1];
      box.appendChild(d);
    });
  }

  function renderHeat(rows) {
    var svg = el("svgHeat");
    svg.innerHTML = "";
    var X0 = 90, DX = 54, Y0 = 44, DY = 46;
    DATA.months.forEach(function (m, mi) {
      var t = svgEl("text", { x: X0 + mi * DX + 6, y: 24, "class": "lbl" });
      t.textContent = m; svg.appendChild(t);
    });
    rows.forEach(function (r, ri) {
      var lab = svgEl("text", { x: 6, y: Y0 + ri * DY + 26, "class": "lbl", "data-row-label": r.name });
      lab.textContent = r.name; svg.appendChild(lab);
      r.values.forEach(function (v, mi) {
        var g = gradeOf(v);
        var rc = svgEl("rect", {
          x: X0 + mi * DX, y: Y0 + ri * DY, width: 48, height: 38, rx: 4,
          fill: g[3], "class": "cell", "data-row": r.name, "data-month": mi + 1,
          "data-value": v, "data-grade": g[2]
        });
        rc.addEventListener("mouseenter", function (ev) {
          var tip = el("tooltip");
          tip.textContent = r.name + " · " + DATA.months[mi] + " · " + v + " " + DATA.unit + " · " + g[2];
          tip.hidden = false;
          tip.style.left = (ev.clientX + 8) + "px";
          tip.style.top = (ev.clientY + 8) + "px";
        });
        rc.addEventListener("mouseleave", function () { el("tooltip").hidden = true; });
        svg.appendChild(rc);
      });
    });
  }

  function renderStack(rows) {
    var svg = el("svgStack");
    svg.innerHTML = "";
    var X0 = 90, DX = 54, BASE = 290, SCALE = 230;
    var totals = DATA.months.map(function (_m, mi) {
      return rows.reduce(function (s, r) { return s + r.values[mi]; }, 0);
    });
    var maxT = Math.max.apply(null, totals.concat([1]));
    DATA.months.forEach(function (m, mi) {
      var t = svgEl("text", { x: X0 + mi * DX + 6, y: 312, "class": "lbl" });
      t.textContent = m; svg.appendChild(t);
      var y = BASE;
      rows.forEach(function (r) {
        var ri = DATA.rows.indexOf(r);
        var h = r.values[mi] / maxT * SCALE;
        var rc = svgEl("rect", {
          x: X0 + mi * DX, y: y - h, width: 48, height: h, "class": "seg",
          fill: ROW_COLORS[ri % ROW_COLORS.length], "data-row": r.name,
          "data-month": mi + 1, "data-value": r.values[mi]
        });
        svg.appendChild(rc);
        y -= h;
      });
    });
    svg.setAttribute("data-totals", totals.join(","));
  }

  function renderLine(rows) {
    var svg = el("svgLine");
    svg.innerHTML = "";
    var X0 = 90, DX = 54, BASE = 130, SCALE = 100;
    var means = DATA.months.map(function (_m, mi) {
      if (!rows.length) { return 0; }
      return rows.reduce(function (s, r) { return s + r.values[mi]; }, 0) / rows.length;
    });
    var maxM = Math.max.apply(null, means.concat([1]));
    var pts = means.map(function (v, mi) {
      return (X0 + mi * DX + 24) + "," + (BASE - v / maxM * SCALE).toFixed(1);
    }).join(" ");
    svg.appendChild(svgEl("line", { x1: 80, y1: BASE, x2: 750, y2: BASE, "class": "axis" }));
    svg.appendChild(svgEl("polyline", { points: pts, fill: "none", stroke: "#1c7ed6", "stroke-width": 2, id: "meanLine" }));
    means.forEach(function (v, mi) {
      svg.appendChild(svgEl("circle", {
        cx: X0 + mi * DX + 24, cy: (BASE - v / maxM * SCALE).toFixed(1), r: 3, fill: "#1c7ed6",
        "data-mean": v.toFixed(2), "data-month": mi + 1
      }));
      var t = svgEl("text", { x: X0 + mi * DX + 14, y: 152, "class": "lbl" });
      t.textContent = DATA.months[mi]; svg.appendChild(t);
    });
    svg.setAttribute("data-means", means.map(function (v) { return v.toFixed(2); }).join(","));
  }

  function csvText(rows) {
    var out = ["对象," + DATA.months.join(",")];
    rows.forEach(function (r) { out.push(r.name + "," + r.values.join(",")); });
    return out.join("\n");
  }

  function render() {
    var rows = shownRows();
    renderHeat(rows);
    renderStack(rows);
    renderLine(rows);
  }

  function init() {
    renderFilters();
    renderLegend();
    el("sortSel").addEventListener("change", function () { state.sort = this.value; render(); });
    el("themeSel").addEventListener("change", function () {
      state.theme = this.value;
      document.documentElement.setAttribute("data-theme", state.theme);
    });
    el("exportBtn").addEventListener("click", function () {
      var t = csvText(shownRows());
      el("csvOut").textContent = t;
      try {
        var blob = new Blob([t], { type: "text/csv;charset=utf-8" });
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "export.csv";
        document.body.appendChild(a); a.click(); a.remove();
      } catch (e) { /* headless 环境不支持下载时忽略 */ }
    });
    render();
  }

  fetch("../data.json").then(function (r) { return r.json(); }).then(function (d) {
    DATA = d;
    init();
  });
})();
