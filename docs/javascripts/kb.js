// Zoom delle immagini: clic per ingrandire, clic o Esc per chiudere.
// Usa la delega degli eventi, quindi funziona anche con navigation.instant.
(function () {
  function close() {
    document.querySelectorAll(".kb-lightbox").forEach(function (box) {
      box.classList.remove("is-open");
      setTimeout(function () { box.remove(); }, 180);
    });
  }

  document.addEventListener("click", function (event) {
    var img = event.target.closest(".md-typeset img");
    if (!img || img.closest("a") || img.closest(".kb-lightbox") || img.closest(".twemoji")) return;

    var box = document.createElement("div");
    box.className = "kb-lightbox";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", img.alt || "Immagine");

    var big = document.createElement("img");
    big.src = img.currentSrc || img.src;
    big.alt = img.alt || "";
    box.appendChild(big);

    box.addEventListener("click", close);
    document.body.appendChild(box);
    requestAnimationFrame(function () { box.classList.add("is-open"); });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") close();
  });
})();
