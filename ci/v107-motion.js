(function () {
  "use strict";
  const selector = "#animeGrid img,#trendingShowcaseStrip img,.showcase-card img,#seasonTabs img";
  const settle = (img) => {
    if (img instanceof HTMLImageElement) img.classList.add("v107-image-settled");
  };
  document.addEventListener("load", (event) => {
    if (event.target instanceof HTMLImageElement && event.target.matches(selector)) settle(event.target);
  }, true);
  document.addEventListener("error", (event) => {
    if (event.target instanceof HTMLImageElement && event.target.matches(selector)) settle(event.target);
  }, true);
  const scan = (scope) => {
    if (!scope) return;
    if (scope instanceof HTMLImageElement && scope.matches(selector) && scope.complete) settle(scope);
    if (scope.querySelectorAll) scope.querySelectorAll(selector).forEach((img) => { if (img.complete) settle(img); });
  };
  scan(document);
  const grid = document.getElementById("animeGrid");
  if (grid && typeof MutationObserver === "function") {
    new MutationObserver((records) => {
      records.forEach((record) => record.addedNodes.forEach((node) => {
        if (node.nodeType === 1) scan(node);
      }));
    }).observe(grid, { childList: true, subtree: true });
  }
  document.addEventListener("click", (event) => {
    const button = event.target && event.target.closest && event.target.closest(
      "#syncPostersBtn,#refreshNewsHubBtn,#scanNewSeasonsNowBtn,button[onclick*='autoFixPosters']"
    );
    if (!button || button.disabled) return;
    button.classList.add("v107-is-refreshing");
    window.setTimeout(() => button.classList.remove("v107-is-refreshing"), 1900);
  }, true);
})();