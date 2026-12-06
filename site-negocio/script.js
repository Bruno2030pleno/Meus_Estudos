// Menu mobile
const navToggle = document.getElementById("navToggle");
const nav = document.getElementById("nav");

if (navToggle && nav) {
  navToggle.addEventListener("click", () => {
    const isOpen = nav.classList.toggle("is-open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
    navToggle.setAttribute("aria-label", isOpen ? "Fechar menu" : "Abrir menu");
  });
  nav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      nav.classList.remove("is-open");
      navToggle.setAttribute("aria-expanded", "false");
      navToggle.setAttribute("aria-label", "Abrir menu");
    });
  });
}

// Filtro de exemplos por ramo
const filterButtons = document.querySelectorAll(".filter[data-filter]");
const bizCards = document.querySelectorAll(".biz-card[data-category]");
const examplesEmpty = document.getElementById("examplesEmpty");
if (filterButtons.length && bizCards.length) {
  filterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      filterButtons.forEach((b) => b.classList.toggle("is-active", b === btn));
      const filter = btn.dataset.filter;
      let visible = 0;
      bizCards.forEach((card) => {
        const show = filter === "all" || card.dataset.category === filter;
        card.hidden = !show;
        if (show) visible++;
      });
      if (examplesEmpty) examplesEmpty.hidden = visible !== 0;
    });
  });
}

// Ano automático no rodapé
const footerYear = document.getElementById("footerYear");
if (footerYear) {
  footerYear.textContent = `© ${new Date().getFullYear()} BrunoDev`;
}

// Registro simples de cliques no WhatsApp (pronto para ligar no Meta Pixel/GA depois)
// Para ativar: descomente a linha do fbq/gtag após instalar o pixel.
document.querySelectorAll('a[href*="wa.me"]').forEach((link) => {
  link.addEventListener("click", () => {
    // if (window.fbq) fbq("track", "Contact");
    // if (window.gtag) gtag("event", "click_whatsapp");
    console.debug("[BrunoDev] clique no WhatsApp:", link.href);
  });
});
