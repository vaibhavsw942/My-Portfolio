(function () {
  // typing effect
  var el = document.getElementById("typed");
  if (el) {
    var words = ["AI Engineer", "ML Engineer", "Data Scientist"], w = 0, c = 0, del = false;
    (function tick() {
      var word = words[w];
      el.textContent = word.slice(0, c);
      if (!del && c < word.length) { c++; return setTimeout(tick, 100); }
      if (!del) { del = true; return setTimeout(tick, 2000); }
      if (c > 0) { c--; return setTimeout(tick, 50); }
      del = false; w = (w + 1) % words.length; setTimeout(tick, 100);
    })();
  }
  // tabs
  var tabs = document.querySelectorAll(".tab[data-tab]");
  tabs.forEach(function (t) {
    t.addEventListener("click", function () {
      tabs.forEach(function (x) { x.classList.remove("on"); });
      document.querySelectorAll(".panel").forEach(function (p) { p.classList.remove("on"); });
      t.classList.add("on");
      document.getElementById("p-" + t.dataset.tab).classList.add("on");
    });
  });
  // certificates: see more / less
  var more = document.getElementById("moreCerts"), grid = document.getElementById("certGrid");
  if (more) more.addEventListener("click", function () {
    var open = grid.classList.toggle("certs-open");
    more.textContent = open ? "See Less" : "See More";
  });
  // mobile menu + active link
  var burger = document.getElementById("burger"), links = document.getElementById("links");
  if (burger) {
    burger.addEventListener("click", function () { links.classList.toggle("open"); });
    links.addEventListener("click", function () { links.classList.remove("open"); });
    var secs = ["home", "about", "portfolio", "contact"].map(function (id) { return document.getElementById(id); });
    window.addEventListener("scroll", function () {
      var y = window.scrollY + 120, cur = "home";
      secs.forEach(function (s) { if (s && s.offsetTop <= y) cur = s.id; });
      links.querySelectorAll("a").forEach(function (a) { a.classList.toggle("on", a.getAttribute("href") === "#" + cur); });
    }, { passive: true });
  }
})();
