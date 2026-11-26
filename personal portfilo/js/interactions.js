import { personal } from "./data.js";

export function setupNavigation() {
  const header = document.querySelector(".site-header");
  const toggle = document.querySelector(".menu-toggle");
  const links = document.querySelector(".nav-links");

  const updateHeader = () => header.classList.toggle("scrolled", window.scrollY > 30);
  updateHeader();
  window.addEventListener("scroll", updateHeader, { passive: true });

  toggle.addEventListener("click", () => {
    const open = toggle.getAttribute("aria-expanded") === "true";
    toggle.setAttribute("aria-expanded", String(!open));
    toggle.setAttribute("aria-label", open ? "Open menu" : "Close menu");
    links.classList.toggle("open", !open);
  });

  links.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      links.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-label", "Open menu");
    });
  });

  const sections = [...document.querySelectorAll("[data-section]")];
  const navLinks = [...document.querySelectorAll(".nav-link")];
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      navLinks.forEach((link) => link.classList.toggle("active", link.getAttribute("href") === `#${entry.target.id}`));
    });
  }, { rootMargin: "-35% 0px -55%", threshold: 0 });
  sections.forEach((section) => observer.observe(section));
}

export function setupTheme() {
  const button = document.querySelector(".theme-toggle");
  const saved = localStorage.getItem("portfolio-theme");
  if (saved) document.documentElement.dataset.theme = saved;
  const updateLabel = () => button.setAttribute("aria-label", document.documentElement.dataset.theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
  updateLabel();
  button.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("portfolio-theme", next);
    updateLabel();
  });
}

export function setupProjectModal() {
  const modal = document.getElementById("projectModal");
  const content = document.getElementById("modalContent");
  const close = modal.querySelector(".modal-close");

  close.addEventListener("click", () => modal.close());
  modal.addEventListener("click", (event) => {
    if (event.target === modal) modal.close();
  });

  return (project) => {
    const links = [
      project.live ? `<a class="button button-primary" href="${project.live}" target="_blank" rel="noreferrer">Live Demo ↗</a>` : "",
      project.github ? `<a class="button button-secondary" href="${project.github}" target="_blank" rel="noreferrer">GitHub Repository ↗</a>` : ""
    ].join("");
    content.innerHTML = `
      <div class="modal-category">${project.category}</div>
      <h2 id="modalTitle">${project.title}</h2>
      <p>${project.longDescription}</p>
      <div class="tag-row">${project.stack.map((item) => `<span class="tag">${item}</span>`).join("")}</div>
      ${links ? `<div class="modal-links">${links}</div>` : `<span class="modal-placeholder">Verified links unavailable — add before publishing</span>`}
    `;
    if (typeof modal.showModal === "function") modal.showModal();
  };
}

export function setupContactForm() {
  const form = document.getElementById("contactForm");
  const status = document.getElementById("formStatus");
  const endpoint = personal.formspreeEndpoint;

  const validate = () => {
    let valid = true;
    ["name", "email", "subject", "message"].forEach((fieldName) => {
      const field = form.elements[fieldName];
      const row = field.closest(".form-row");
      const error = row.querySelector(".field-error");
      let message = "";
      if (!field.value.trim()) message = "This field is required.";
      if (fieldName === "email" && field.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value)) message = "Enter a valid email address.";
      row.classList.toggle("invalid", Boolean(message));
      error.textContent = message;
      if (message) valid = false;
    });
    return valid;
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    status.textContent = "";
    if (!validate()) {
      status.textContent = "Please correct the highlighted fields.";
      return;
    }
    if (endpoint.includes("your-form-id")) {
      status.textContent = "Form endpoint not configured. Update the Formspree ID in js/data.js.";
      return;
    }

    const submit = form.querySelector(".form-submit");
    submit.disabled = true;
    submit.textContent = "Sending...";
    try {
      const response = await fetch(endpoint, {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" }
      });
      if (!response.ok) throw new Error("Form submission failed");
      form.reset();
      status.textContent = "Message sent successfully.";
    } catch (error) {
      status.textContent = "The message could not be sent. Please try again or use the email link.";
    } finally {
      submit.disabled = false;
      submit.innerHTML = 'Send Message <span aria-hidden="true">↗</span>';
    }
  });
}

export function setupCursorAndMagnet() {
  if (!window.matchMedia("(pointer:fine)").matches) return;
  const dot = document.querySelector(".cursor-dot");
  const ring = document.querySelector(".cursor-ring");
  let ringX = 0;
  let ringY = 0;
  let mouseX = 0;
  let mouseY = 0;
  dot.style.opacity = "1";
  ring.style.opacity = "1";

  document.addEventListener("mousemove", (event) => {
    mouseX = event.clientX;
    mouseY = event.clientY;
    dot.style.transform = `translate(${mouseX - 2}px,${mouseY - 2}px)`;
  });
  const animateCursor = () => {
    ringX += (mouseX - ringX) * 0.16;
    ringY += (mouseY - ringY) * 0.16;
    ring.style.transform = `translate(${ringX - 18}px,${ringY - 18}px)`;
    requestAnimationFrame(animateCursor);
  };
  animateCursor();

  document.querySelectorAll(".magnetic").forEach((element) => {
    element.addEventListener("mousemove", (event) => {
      const rect = element.getBoundingClientRect();
      const x = (event.clientX - rect.left - rect.width / 2) * 0.12;
      const y = (event.clientY - rect.top - rect.height / 2) * 0.12;
      element.style.transform = `translate(${x}px,${y}px)`;
    });
    element.addEventListener("mouseleave", () => {
      element.style.transform = "";
    });
  });
}

export function setupScrollProgress() {
  const progress = document.getElementById("scrollProgress");
  const update = () => {
    const height = document.documentElement.scrollHeight - window.innerHeight;
    progress.style.width = `${height > 0 ? (window.scrollY / height) * 100 : 0}%`;
  };
  window.addEventListener("scroll", update, { passive: true });
  update();
}

export function setupCopyEmail() {
  document.querySelectorAll("[data-copy-email]").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(button.dataset.copyEmail);
        button.textContent = "Copied";
      } catch {
        button.textContent = "Select email";
      }
    });
  });
}
