import { daily, fmt, totals, weekly } from "./charts.js";

const el = id => document.getElementById(id);
const profile = el("profile-form");
const meals = el("add-meal");
const labels = { breakfast: "Kahvaltı", lunch: "Öğle", dinner: "Akşam", snack: "Ara öğün" };
let userId = Number(localStorage.getItem("userId"));
let target;
let foods = [];
let refreshId = 0;

function notice(message = "") {
  el("notice").textContent = message;
  el("notice").hidden = !message;
  if (message) el("notice").scrollIntoView({ block: "nearest" });
}

async function api(path, method = "GET", data) {
  let response;
  try {
    response = await fetch("/api/" + path, {
      method,
      headers: data && { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
  } catch {
    throw new Error("Sunucuya bağlanılamadı. Bağlantınızı kontrol edin.");
  }
  if (response.status === 204) return;
  const result = await response.json().catch(() => null);
  if (!response.ok || !result) {
    const detail = result?.detail;
    const message = typeof detail === "string" && detail !== "Not Found"
      ? detail : "İşlem tamamlanamadı. Lütfen tekrar deneyin.";
    throw Object.assign(new Error(message), { status: response.status });
  }
  return result;
}

for (const input of document.querySelectorAll('input[type="number"]')) {
  input.addEventListener("input", () => input.setCustomValidity(""));
  input.addEventListener("invalid", () => {
    const name = input.labels[0].textContent;
    const range = input.validity.rangeOverflow || input.validity.rangeUnderflow;
    const message = range
      ? `${name} için ${input.min} ile ${input.max} arasında bir değer girin.`
      : `${name} için geçerli bir sayı girin.`;
    input.setCustomValidity(message);
  });
}

function onSubmit(form, action) {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const button = form.querySelector("button");
    if (button.disabled) return;
    button.disabled = true;
    notice();
    try {
      await action();
    } catch (error) {
      notice(error.message);
    } finally {
      button.disabled = false;
    }
  });
}

async function loadPlan() {
  const plan = await api(`users/${userId}/energy-plan`).catch(error => {
    el("plan").textContent = "Enerji planı alınamadı.";
    throw error;
  });
  target = plan.target_kcal;
  el("plan").replaceChildren();
  for (const [label, value] of Object.entries({
    BMR: plan.bmr, TDEE: plan.tdee, Hedef: target,
    Protein: plan.protein_g, Karbonhidrat: plan.carbs_g, Yağ: plan.fat_g
  })) {
    const term = document.createElement("dt");
    term.textContent = label;
    const amount = document.createElement("dd");
    amount.textContent = fmt(value) + (["BMR", "TDEE", "Hedef"].includes(label) ? " kcal" : " g");
    el("plan").append(term, amount);
  }
}

async function saveProfile(payload) {
  if (userId) {
    try {
      return await api(`users/${userId}`, "PUT", payload);
    } catch (error) {
      // Sunucu sıfırlandıysa eski kayıt yoktur; profil yeniden oluşturulur.
      if (error.status !== 404) throw error;
    }
  }
  return api("users", "POST", payload);
}

onSubmit(profile, async () => {
  const payload = Object.fromEntries(new FormData(profile));
  for (const key of ["age", "weight_kg", "height_cm"]) payload[key] = Number(payload[key]);
  const user = await saveProfile(payload);
  userId = user.id;
  localStorage.setItem("userId", userId);
  profile.querySelector("button").textContent = "Güncelle";
  ++refreshId;
  target = null;
  el("plan").textContent = "Hedefler hesaplanıyor…";
  await loadPlan();
  el("plan").scrollIntoView({ block: "nearest" });
});

onSubmit(el("search"), async () => {
  meals.hidden = true;
  el("matches").textContent = "";
  const query = el("query").value.trim();
  if (!query) throw new Error("Aramak için besin adı yazın.");
  const results = await api("foods?q=" + encodeURIComponent(query));
  if (query !== el("query").value.trim()) return;
  foods = results;
  el("matches").textContent = foods.length ? `${foods.length} sonuç` : "Besin bulunamadı.";
  el("food").replaceChildren();
  for (const food of foods) {
    el("food").add(new Option(food.name, food.id));
  }
  meals.hidden = !foods.length;
  if (foods.length) showPortion();
});

function showPortion() {
  const food = foods[el("food").selectedIndex];
  if (!food) return;
  el("nutrition").textContent = "100 g için " + nutrients(food);
  const grams = el("grams").valueAsNumber;
  el("portion").textContent = el("grams").validity.valid
    ? `${fmt(grams)} g için ${nutrients(totals([{ food, grams }]))}`
    : "";
}

el("food").addEventListener("change", showPortion);
el("grams").addEventListener("input", showPortion);

function nutrients(values) {
  return [
    `${fmt(values.kcal)} kcal`, `Protein ${fmt(values.protein_g)} g`,
    `Karbonhidrat ${fmt(values.carbs_g)} g`, `Yağ ${fmt(values.fat_g)} g`
  ].join(" · ");
}

el("query").addEventListener("input", () => {
  meals.hidden = true;
  el("matches").textContent = "";
  notice();
});

function dateKey(day) {
  const month = String(day.getMonth() + 1).padStart(2, "0");
  return `${day.getFullYear()}-${month}-${String(day.getDate()).padStart(2, "0")}`;
}

onSubmit(meals, async () => {
  if (!userId) throw new Error("Önce Profil sekmesinden bilgilerinizi kaydedin.");
  await api("meals", "POST", {
    user_id: userId, food_id: Number(el("food").value), grams: el("grams").valueAsNumber,
    meal_type: el("kind").value, date: dateKey(new Date())
  });
  meals.hidden = true;
  el("search").reset();
  meals.reset();
  el("matches").textContent = "Öğün eklendi.";
  await refresh();
});

function showEntries(groups) {
  const container = el("entries");
  container.replaceChildren();
  for (const [type, label] of Object.entries(labels)) {
    const entries = groups[type];
    if (!entries.length) continue;
    const heading = document.createElement("h4");
    const sum = totals(entries);
    heading.textContent = `${label} · ${fmt(sum.kcal)} kcal`;
    const macros = document.createElement("p");
    macros.textContent = [
      `Protein ${fmt(sum.protein_g)} g`, `Karbonhidrat ${fmt(sum.carbs_g)} g`, `Yağ ${fmt(sum.fat_g)} g`
    ].join(" · ");
    container.append(heading, macros);
    for (const item of entries) {
      const row = document.createElement("div");
      row.className = "meal";
      const text = document.createElement("span");
      text.textContent = `${item.food.name} · ${fmt(item.grams)} g · ${fmt(totals([item]).kcal)} kcal`;
      const remove = document.createElement("button");
      remove.textContent = "Sil";
      remove.setAttribute("aria-label", `${label} – ${item.food.name} kaydını sil`);
      remove.onclick = async () => {
        remove.disabled = true;
        notice();
        try {
          await api("meals/" + item.id, "DELETE");
          await refresh();
        } catch (error) {
          notice(error.message);
          remove.disabled = false;
        }
      };
      row.append(text, remove);
      container.append(row);
    }
  }
  if (!container.childElementCount) container.textContent = "Bugün henüz öğün eklemediniz.";
}

async function refresh() {
  const request = ++refreshId;
  const tab = document.querySelector('.tab[aria-selected="true"]').dataset.tab;
  if (tab === "profil") return;
  if (!userId) {
    notice("Öğün takibi için Profil sekmesinden bilgilerinizi kaydedin.");
    return;
  }
  const today = new Date();
  const url = `meals?user_id=${userId}&date=`;
  let planError;
  // Plan hesaplanamasa da öğünler gösterilir.
  if (!target) await loadPlan().catch(error => { planError = error; });
  if (request !== refreshId) return;
  if (tab === "bugun") {
    const groups = await api(url + dateKey(today) + "&grouped=true");
    if (request !== refreshId) return;
    showEntries(groups);
    daily(Object.values(groups).flat(), target);
  } else {
    const days = await Promise.all(Array.from({ length: 7 }, async (_, i) => {
      const day = new Date(today);
      day.setDate(day.getDate() + i - 6);
      const entries = await api(url + dateKey(day));
      const label = day.toLocaleDateString("tr-TR", { day: "2-digit", month: "2-digit" });
      return { label, kcal: totals(entries).kcal };
    }));
    if (request !== refreshId) return;
    weekly(days, target);
  }
  if (planError) notice(planError.message);
}

async function start() {
  if (userId) {
    try {
      const user = await api("users/" + userId);
      for (const field of Object.keys(user)) {
        if (profile.elements.namedItem(field)) profile.elements.namedItem(field).value = user[field];
      }
      profile.querySelector("button").textContent = "Güncelle";
    } catch (error) {
      if (error.status !== 404) throw error;
      localStorage.removeItem("userId");
      userId = null;
      notice("Kayıtlı profil bulunamadı. Lütfen yeniden kaydedin.");
      return;
    }
  }
  if (userId) await loadPlan().catch(error => notice(error.message));
  await refresh();
}

document.addEventListener("tabchange", () => {
  notice();
  refresh().catch(error => notice(error.message));
});
start().catch(error => notice(error.message));
