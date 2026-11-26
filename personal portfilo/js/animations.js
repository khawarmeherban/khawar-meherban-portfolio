export async function setupAnimations() {
  let anime;
  try {
    anime = await import("https://cdn.jsdelivr.net/npm/animejs@4/+esm");
  } catch {
    document.getElementById("preloader")?.classList.add("hidden");
    document.querySelectorAll(".reveal").forEach((element) => {
      element.style.opacity = "1";
      element.style.transform = "none";
    });
    return;
  }

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const preloader = document.getElementById("preloader");
  const markPath = preloader?.querySelector("path");

  if (!reducedMotion && markPath) {
    anime.animate(markPath, {
      draw: "0 1",
      duration: 700,
      ease: "outQuad"
    });
  }
  window.setTimeout(() => preloader?.classList.add("hidden"), reducedMotion ? 120 : 850);

  if (reducedMotion) return;

  anime.animate(".hero-eyebrow", { opacity: [0, 1], translateY: [-12, 0], duration: 700, delay: 650 });
  anime.animate(".title-line", { opacity: [0, 1], translateY: [30, 0], duration: 900, delay: anime.stagger(110, { start: 700 }), ease: "outExpo" });
  anime.animate(".hero-name", { opacity: [0, 1], translateY: [12, 0], duration: 600, delay: 1050 });
  anime.animate(".hero-intro, .role-line, .hero-actions, .hero-socials", { opacity: [0, 1], translateY: [18, 0], duration: 700, delay: anime.stagger(100, { start: 1150 }), ease: "outQuad" });
  anime.animate(".portrait-frame", { opacity: [0, 1], translateX: [40, 0], scale: [.96, 1], duration: 1000, delay: 850, ease: "outExpo" });

  document.querySelectorAll(".reveal").forEach((element) => {
    if (element.closest(".hero")) return;
    anime.onScroll({
      target: element,
      enter: "bottom-=8%",
      leave: "top-=10%",
      sync: false,
      onEnter: () => anime.animate(element, {
        opacity: [0, 1],
        translateY: [24, 0],
        duration: 800,
        ease: "outExpo"
      })
    });
  });

  anime.onScroll({
    target: ".timeline",
    enter: "bottom-=10%",
    leave: "top+=10%",
    onEnter: () => anime.animate(".timeline-progress", {
      height: ["0%", "100%"],
      duration: 1800,
      ease: "linear"
    })
  });

  setupCircuitCanvas(anime);
}

function setupCircuitCanvas(anime) {
  const canvas = document.getElementById("circuitCanvas");
  if (!canvas) return;
  const context = canvas.getContext("2d");
  if (!context) return;
  let width = 0;
  let height = 0;
  let pointerX = 0;
  let pointerY = 0;
  let frame = 0;

  const resize = () => {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
  };
  resize();
  window.addEventListener("resize", resize);
  window.addEventListener("mousemove", (event) => {
    pointerX = (event.clientX / window.innerWidth - 0.5) * 12;
    pointerY = (event.clientY / window.innerHeight - 0.5) * 12;
  }, { passive: true });

  const nodes = Array.from({ length: 14 }, (_, index) => ({
    x: width * (0.58 + ((index * 37) % 38) / 100),
    y: height * (0.14 + ((index * 53) % 68) / 100),
    radius: 1.5 + (index % 3)
  }));

  const draw = () => {
    context.clearRect(0, 0, width, height);
    context.save();
    context.translate(pointerX, pointerY);
    context.strokeStyle = "rgba(77,232,212,.14)";
    context.fillStyle = "rgba(77,232,212,.38)";
    context.lineWidth = 1;

    nodes.forEach((node, index) => {
      const next = nodes[(index + 1) % nodes.length];
      if (index % 3 === 0) {
        context.beginPath();
        context.moveTo(node.x, node.y);
        context.lineTo(next.x, node.y);
        context.lineTo(next.x, next.y);
        context.stroke();
      }
      context.beginPath();
      context.arc(node.x, node.y, node.radius, 0, Math.PI * 2);
      context.fill();
    });
    context.restore();

    frame += 0.008;
    requestAnimationFrame(draw);
  };
  draw();
}

export function setupRotatingRoles(roles) {
  const element = document.getElementById("roleText");
  if (!element || roles.length < 2) return;
  let index = 0;
  window.setInterval(() => {
    index = (index + 1) % roles.length;
    element.style.opacity = "0";
    window.setTimeout(() => {
      element.textContent = roles[index];
      element.style.opacity = "1";
    }, 180);
  }, 2800);
}
