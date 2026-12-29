// Sekme geçişleri: Profil / Bugün / Haftalık
const tabs = Array.from(document.querySelectorAll(".tab"));

function showTab(name) {
  tabs.forEach((tab) => {
    const active = tab.dataset.tab === name;
    tab.setAttribute("aria-selected", String(active));
    tab.tabIndex = active ? 0 : -1;
    document.getElementById(`panel-${tab.dataset.tab}`).hidden = !active;
  });
  document.dispatchEvent(new CustomEvent("tabchange", { detail: name }));
  history.replaceState(null, "", `#${name}`);
}

tabs.forEach((tab, index) => {
  tab.addEventListener("click", () => showTab(tab.dataset.tab));

  // Klavyeyle sol/sağ ok tuşlarıyla sekmeler arasında gezinme
  tab.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
    const step = event.key === "ArrowRight" ? 1 : -1;
    const next = tabs[(index + step + tabs.length) % tabs.length];
    next.focus();
    showTab(next.dataset.tab);
  });
});

// Sayfa #bugun gibi bir adresle açılırsa o sekmeyi göster
const initial = location.hash.slice(1);
if (tabs.some((tab) => tab.dataset.tab === initial)) {
  showTab(initial);
}
