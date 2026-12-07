// Mappa delle note in home: disegna docs/assets/graph.json (generato da
// `python kb_site.py graph`) con force-graph. Si attiva solo se nella pagina
// c'è un <div class="kb-graph">, anche con la navigazione istantanea.
(function () {
  var LIB = "https://cdn.jsdelivr.net/npm/force-graph@1/dist/force-graph.min.js";

  // Colori per area, in ordine fisso (validati per CVD su sfondo chiaro e scuro).
  var PALETTE = {
    light: ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
    dark: ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"],
  };
  var NEUTRAL = { light: "#8c8c8c", dark: "#9c9c9c" };

  function loadLib() {
    if (window.ForceGraph) return Promise.resolve();
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = LIB;
      s.onload = resolve;
      s.onerror = reject;
      document.head.appendChild(s);
    });
  }

  function mode() {
    return document.body.getAttribute("data-md-color-scheme") === "slate" ? "dark" : "light";
  }

  function css(name) {
    return getComputedStyle(document.body).getPropertyValue(name).trim();
  }

  var current = null; // { graph, observers }: il grafo della visita precedente

  function init() {
    if (current && !document.body.contains(current.box)) {
      current.observers.forEach(function (o) { o.disconnect(); });
      current.graph._destructor();
      current = null;
    }
    var box = document.querySelector(".kb-graph");
    if (!box || box.dataset.ready) return;
    box.dataset.ready = "1";

    var jsonUrl = new URL(box.dataset.src, location.href);
    var siteRoot = new URL("..", jsonUrl);

    Promise.all([loadLib(), fetch(jsonUrl).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    })]).then(function (res) {
      draw(box, res[1], siteRoot);
    }).catch(function () {
      box.innerHTML = '<p class="kb-graph-empty">Grafo non disponibile: esegui <code>python kb_site.py graph</code>.</p>';
    });
  }

  function draw(box, data, siteRoot) {
    var byId = {};
    var areas = [];
    data.nodes.forEach(function (n) {
      byId[n.id] = n;
      n.neighbors = [];
      n.links = [];
      if (n.area !== "Home" && areas.indexOf(n.area) < 0) areas.push(n.area);
    });
    data.links.forEach(function (l) {
      var a = byId[l.source], b = byId[l.target];
      a.neighbors.push(b); b.neighbors.push(a);
      a.links.push(l); b.links.push(l);
    });

    function color(n) {
      var i = areas.indexOf(n.area);
      return i < 0 ? NEUTRAL[mode()] : PALETTE[mode()][i % 8];
    }

    var hidden = {};
    var hoverNode = null;
    var hiNodes = new Set();
    var hiLinks = new Set();

    function setHighlight(node) {
      hoverNode = node;
      hiNodes.clear(); hiLinks.clear();
      if (node) {
        hiNodes.add(node);
        node.neighbors.forEach(function (n) { hiNodes.add(n); });
        node.links.forEach(function (l) { hiLinks.add(l); });
      }
      box.style.cursor = node ? "pointer" : null;
    }

    var graph = ForceGraph()(box)
      .graphData(data)
      .nodeId("id")
      .width(box.clientWidth)
      .height(box.clientHeight)
      .backgroundColor("rgba(0,0,0,0)")
      .nodeVal(function (n) { return 1 + n.neighbors.length; })
      .nodeRelSize(3)
      .nodeVisibility(function (n) { return !hidden[n.area]; })
      .linkVisibility(function (l) { return !hidden[l.source.area] && !hidden[l.target.area]; })
      .nodeLabel(function (n) {
        var k = n.neighbors.length;
        return "<b>" + escapeHtml(n.title) + "</b><br>" + escapeHtml(n.area) + " · " + k + (k === 1 ? " collegamento" : " collegamenti");
      })
      .linkColor(function (l) {
        return hiLinks.has(l) ? css("--md-default-fg-color--light") : css("--md-default-fg-color--lightest");
      })
      .linkWidth(function (l) { return hiLinks.has(l) ? 2 : 1; })
      .onNodeHover(setHighlight)
      .onNodeClick(function (n) { location.href = new URL(n.url, siteRoot).href; })
      .nodeCanvasObject(function (n, ctx, scale) {
        var r = Math.sqrt(1 + n.neighbors.length) * 3;
        var dim = hoverNode && !hiNodes.has(n);
        ctx.globalAlpha = dim ? 0.15 : 1;
        ctx.beginPath();
        ctx.arc(n.x, n.y, r, 0, 2 * Math.PI);
        ctx.fillStyle = color(n);
        ctx.fill();
        ctx.lineWidth = 1.5 / scale;
        ctx.strokeStyle = css("--md-default-bg-color");
        ctx.stroke();
        // etichette: hub sempre, le altre quando si ingrandisce o sono evidenziate
        if (!dim && (hiNodes.has(n) || scale > 2.2 || n.neighbors.length >= 6)) {
          var size = 12 / scale;
          ctx.font = (n === hoverNode ? "600 " : "") + size + "px " + (css("--md-text-font-family") || "sans-serif");
          ctx.textAlign = "center";
          ctx.textBaseline = "top";
          ctx.lineWidth = 3 / scale;
          ctx.strokeStyle = css("--md-default-bg-color");
          ctx.strokeText(n.title, n.x, n.y + r + 2 / scale);
          ctx.fillStyle = css("--md-default-fg-color");
          ctx.fillText(n.title, n.x, n.y + r + 2 / scale);
        }
        ctx.globalAlpha = 1;
      })
      .nodePointerAreaPaint(function (n, c, ctx) {
        // area cliccabile più grande del punto
        ctx.fillStyle = c;
        ctx.beginPath();
        ctx.arc(n.x, n.y, Math.sqrt(1 + n.neighbors.length) * 3 + 4, 0, 2 * Math.PI);
        ctx.fill();
      })
      .autoPauseRedraw(false)
      .cooldownTicks(150)
      .onEngineStop(function () {
        if (!box.dataset.fitted) { box.dataset.fitted = "1"; graph.zoomToFit(400, 40); }
      });

    // Legenda: un pulsante per area, clic per mostrarla/nasconderla
    var legend = document.querySelector(".kb-graph-legend");
    function renderLegend() {
      legend.innerHTML = "";
      areas.concat(["Home"]).forEach(function (area) {
        var count = data.nodes.filter(function (n) { return n.area === area; }).length;
        var b = document.createElement("button");
        b.type = "button";
        b.className = "kb-graph-area" + (hidden[area] ? " is-off" : "");
        b.setAttribute("aria-pressed", hidden[area] ? "false" : "true");
        var swatch = document.createElement("span");
        swatch.className = "kb-graph-swatch";
        swatch.style.background = color({ area: area });
        b.appendChild(swatch);
        b.appendChild(document.createTextNode(area + " (" + count + ")"));
        b.addEventListener("click", function () {
          hidden[area] = !hidden[area];
          renderLegend();
        });
        legend.appendChild(b);
      });
    }
    renderLegend();

    // Ricerca: centra e mette in evidenza la nota scelta
    var input = document.querySelector(".kb-graph-search");
    var list = document.getElementById("kb-graph-titles");
    data.nodes.slice().sort(function (a, b) { return a.title.localeCompare(b.title); }).forEach(function (n) {
      var o = document.createElement("option");
      o.value = n.title;
      list.appendChild(o);
    });
    input.addEventListener("change", function () {
      var q = input.value.trim().toLowerCase();
      var n = data.nodes.find(function (x) { return x.title.toLowerCase() === q; }) ||
              data.nodes.find(function (x) { return x.title.toLowerCase().indexOf(q) >= 0; });
      if (!n || !q) return;
      hidden[n.area] = false;
      renderLegend();
      setHighlight(n);
      graph.centerAt(n.x, n.y, 600);
      graph.zoom(3, 600);
    });

    // Ridimensionamento e cambio tema chiaro/scuro
    var resize = new ResizeObserver(function () { graph.width(box.clientWidth).height(box.clientHeight); });
    resize.observe(box);
    var theme = new MutationObserver(renderLegend);
    theme.observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
    current = { box: box, graph: graph, observers: [resize, theme] };
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  if (window.document$ && window.document$.subscribe) {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
