(function () {
  var button = document.querySelector(".menu-toggle");
  var menu = document.getElementById("mobile-menu");
  if (button && menu) {
    function setMenu(open) {
      button.setAttribute("aria-expanded", String(open));
      button.setAttribute("aria-label", open ? "Close navigation menu" : "Open navigation menu");
      menu.classList.toggle("open", open);
    }
    button.addEventListener("click", function () {
      setMenu(button.getAttribute("aria-expanded") !== "true");
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) setMenu(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setMenu(false);
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 900) setMenu(false);
    });
  }

  var track = document.getElementById("review-track");
  if (track) {
    var carousel = document.querySelector(".review-carousel");
    var slides = Array.from(track.children);
    var dots = document.getElementById("review-dots");
    var index = 0;
    var timer;
    var startX = 0;
    slides.forEach(function (_, i) {
      var dot = document.createElement("button");
      dot.className = "review-dot" + (i === 0 ? " active" : "");
      dot.type = "button";
      dot.setAttribute("aria-label", "Show review " + (i + 1));
      dot.addEventListener("click", function () {
        show(i);
        restart();
      });
      dots.appendChild(dot);
    });
    var viewport = carousel ? carousel.querySelector(".review-viewport") : null;
    function syncHeight() {
      if (!viewport) return;
      viewport.style.height = slides[index].offsetHeight + "px";
    }
    function show(next) {
      index = (next + slides.length) % slides.length;
      track.style.transform = "translateX(-" + index * 100 + "%)";
      slides.forEach(function (slide, i) {
        slide.setAttribute("aria-hidden", i === index ? "false" : "true");
      });
      Array.from(dots.children).forEach(function (dot, i) {
        dot.classList.toggle("active", i === index);
      });
      syncHeight();
    }
    function start() {
      clearInterval(timer);
      if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        timer = setInterval(function () {
          show(index + 1);
        }, 5500);
      }
    }
    function stop() {
      clearInterval(timer);
    }
    function restart() {
      stop();
      start();
    }
    var prev = document.getElementById("review-prev");
    var next = document.getElementById("review-next");
    if (prev) prev.addEventListener("click", function () { show(index - 1); restart(); });
    if (next) next.addEventListener("click", function () { show(index + 1); restart(); });
    if (carousel) {
      carousel.addEventListener("mouseenter", stop);
      carousel.addEventListener("mouseleave", start);
      carousel.addEventListener("focusin", stop);
      carousel.addEventListener("focusout", start);
      carousel.addEventListener("touchstart", function (e) {
        startX = e.changedTouches[0].screenX;
        stop();
      }, { passive: true });
      carousel.addEventListener("touchend", function (e) {
        var delta = e.changedTouches[0].screenX - startX;
        if (Math.abs(delta) > 45) show(index + (delta < 0 ? 1 : -1));
        start();
      }, { passive: true });
    }
    show(0);
    start();
    window.addEventListener("resize", syncHeight);
    slides.forEach(function (slide) {
      slide.querySelectorAll("img").forEach(function (image) {
        if (!image.complete) image.addEventListener("load", syncHeight);
      });
    });
  }

  var galleryToggle = document.getElementById("gallery-toggle");
  if (galleryToggle) {
    galleryToggle.addEventListener("click", function () {
      var gallery = document.getElementById("work-gallery");
      var expanded = gallery.classList.toggle("expanded");
      galleryToggle.setAttribute("aria-expanded", String(expanded));
      galleryToggle.textContent = expanded ? "Show less" : "See more";
    });
  }

  document.querySelectorAll(".quote-conversion").forEach(function (link) {
    link.addEventListener("click", function () {
      if (typeof gtag === "function") {
        gtag("event", "conversion", {
          send_to: "AW-18464052389/ORDPCO-zr_8cEKWprORE",
          value: 1.0,
          currency: "USD",
        });
      }
    });
  });
})();
