import { personal, about, experiences, skillGroups, projects, education, credentials, community, interests } from "./data.js";
import { setupAnimations, setupRotatingRoles } from "./animations.js";
import {
  setupNavigation,
  setupTheme,
  setupProjectModal,
  setupContactForm,
  setupCursorAndMagnet,
  setupScrollProgress,
  setupCopyEmail
} from "./interactions.js";

document.body.classList.add("js-ready");

document.getElementById("availabilityText").textContent = personal.availability;
document.getElementById("roleText").textContent = personal.roles[0];
document.getElementById("aboutIntro").textContent = about.intro;
document.getElementById("aboutDetail").textContent = about.detail;
document.getElementById("copyrightYear").textContent = new Date().getFullYear();

document.getElementById("heroSocials").innerHTML = `
  <a href="${personal.linkedin}" target="_blank" rel="noreferrer">LinkedIn ↗</a>
  <a href="${personal.github}" target="_blank" rel="noreferrer">GitHub ↗</a>
`;

document.getElementById("aboutInfo").innerHTML = `<dl class="info-grid-inner">${about.info.map(([label, value]) => `
  <div class="info-card"><dt>${label}</dt><dd>${value}</dd></div>
`).join("")}</dl>`;

document.getElementById("timeline").innerHTML = `
  <div class="timeline-progress"></div>
  ${experiences.map((item) => `
    <article class="timeline-item reveal">
      <div class="timeline-year">${item.dates}</div>
      <div class="timeline-node"></div>
      <div class="timeline-card">
        <h3>${item.organization}</h3>
        <h4>${item.position}</h4>
        <p>${item.description}</p>
        <ul>${item.responsibilities.map((responsibility) => `<li>${responsibility}</li>`).join("")}</ul>
        <div class="tag-row">${item.technologies.map((technology) => `<span class="tag">${technology}</span>`).join("")}</div>
      </div>
    </article>
  `).join("")}
`;

document.getElementById("skillsGrid").innerHTML = skillGroups.map((group) => `
  <article class="skill-card reveal">
    <div class="skill-card-head"><span>${group.number}</span><span>${group.level}</span></div>
    <h3>${group.title}</h3>
    <div class="skill-tags">${group.skills.map((skill) => `<span class="skill-tag">${skill}</span>`).join("")}</div>
  </article>
`).join("");

const filters = ["All", ...new Set(projects.map((project) => project.category))];
const filterContainer = document.getElementById("projectFilters");
filterContainer.innerHTML = filters.map((filter) => `
  <button class="filter-button${filter === "All" ? " active" : ""}" type="button" data-filter="${filter}" aria-pressed="${filter === "All"}">${filter}</button>
`).join("");

const openProjectModal = setupProjectModal();
const projectGrid = document.getElementById("projectGrid");

function renderProjects(filter = "All") {
  const visible = filter === "All" ? projects : projects.filter((project) => project.category === filter);
  projectGrid.innerHTML = visible.map((project) => `
    <article class="project-card reveal${project.featured ? " featured" : ""} accent-${project.accent}" data-project-title="${project.title}" tabindex="0" role="button" aria-label="View details for ${project.title}">
      <div class="project-visual"></div>
      <span class="project-open" aria-hidden="true">↗</span>
      <div class="project-meta">
        <div class="project-category">${project.category} / ${project.status}</div>
        <h3>${project.title}</h3>
        <p>${project.description}</p>
      </div>
    </article>
  `).join("");

  projectGrid.querySelectorAll(".project-card").forEach((card) => {
    const project = projects.find((item) => item.title === card.dataset.projectTitle);
    const open = () => openProjectModal(project);
    card.addEventListener("click", open);
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        open();
      }
    });
    if (window.matchMedia("(pointer:fine)").matches && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      card.addEventListener("mousemove", (event) => {
        const rect = card.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width - 0.5;
        const y = (event.clientY - rect.top) / rect.height - 0.5;
        card.style.transform = `perspective(900px) rotateY(${x * 4}deg) rotateX(${y * -4}deg) translateY(-3px)`;
      });
      card.addEventListener("mouseleave", () => card.style.transform = "");
    }
  });
}
renderProjects();

filterContainer.addEventListener("click", (event) => {
  const button = event.target.closest(".filter-button");
  if (!button) return;
  filterContainer.querySelectorAll(".filter-button").forEach((item) => {
    item.classList.toggle("active", item === button);
    item.setAttribute("aria-pressed", String(item === button));
  });
  renderProjects(button.dataset.filter);
});

document.getElementById("degreeCard").innerHTML = `
  <small>Degree / Placeholder dates</small>
  <h3>${education.degree}</h3>
  <p>${education.institution}</p>
`;

document.getElementById("learningCard").innerHTML = `
  <small>Continuous learning</small>
  <div class="learning-list">${education.learning.map(([title, detail]) => `
    <div class="learning-item"><strong>${title}</strong><span>${detail}</span></div>
  `).join("")}</div>
`;

document.getElementById("credentialsGrid").innerHTML = credentials.map((credential) => {
  const action = credential.href
    ? `<a href="${credential.href}"${credential.href.startsWith("http") ? ' target="_blank" rel="noreferrer"' : ' target="_blank"'}>${credential.kind === "Course page" ? "Course page ↗" : credential.href.startsWith("http") ? "Verify certificate ↗" : "View certificate ↗"}</a>`
    : `<span class="credential-note">${credential.note}</span>`;

  return `
    <article class="credential-card reveal">
      <div class="credential-card-top"><span>${credential.kind}</span>${credential.date ? `<span>${credential.date}</span>` : ""}</div>
      <h4>${credential.title}</h4>
      <p>${credential.issuer}</p>
      ${action}
    </article>
  `;
}).join("");

document.getElementById("communityGrid").innerHTML = community.map((item) => `
  <article class="community-card reveal">
    <span>${item.mark}</span>
    <h3>${item.title}</h3>
    <p>${item.text}</p>
  </article>
`).join("");

document.getElementById("interestOrbit").innerHTML = interests.map((interest) => `
  <div class="interest-item reveal">${interest}</div>
`).join("");

document.getElementById("contactDetails").innerHTML = `
  <div class="contact-detail"><span>Email</span><a href="mailto:${personal.email}">${personal.email}</a></div>
  <div class="contact-detail"><span>LinkedIn</span><a href="${personal.linkedin}" target="_blank" rel="noreferrer">Visit profile ↗</a></div>
  <div class="contact-detail"><span>GitHub</span><a href="${personal.github}" target="_blank" rel="noreferrer">Visit profile ↗</a></div>
  <div class="contact-detail"><span>Location</span><span>${personal.location}</span></div>
  <div class="contact-detail"><span>Copy email</span><button type="button" data-copy-email="${personal.email}">Copy</button></div>
`;

document.getElementById("footerLinks").innerHTML = `
  <a href="${personal.linkedin}" target="_blank" rel="noreferrer">LinkedIn</a>
  <a href="${personal.github}" target="_blank" rel="noreferrer">GitHub</a>
  <a href="#projects">Projects</a>
  <a href="#contact">Contact</a>
`;

setupNavigation();
setupTheme();
setupContactForm();
setupCursorAndMagnet();
setupScrollProgress();
setupCopyEmail();
setupRotatingRoles(personal.roles);
setupAnimations();
