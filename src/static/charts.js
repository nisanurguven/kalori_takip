const number = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 1 });
export const fmt = value => number.format(value);

export function totals(entries) {
  const values = { kcal: 0, protein_g: 0, carbs_g: 0, fat_g: 0 };
  for (const entry of entries) {
    for (const key of Object.keys(values)) {
      values[key] += entry.food[key] * entry.grams / 100;
    }
  }
  return values;
}

function draw(id, config) {
  if (!window.Chart) return;
  const canvas = document.getElementById(id);
  Chart.getChart(canvas)?.destroy();
  if (config) new Chart(canvas, config);
}

export function daily(entries, target) {
  const { kcal, protein_g, carbs_g, fat_g } = totals(entries);
  const progress = document.getElementById("calories");
  progress.hidden = !target;
  const values = document.getElementById("daily-values");
  if (target) {
    const remaining = target - kcal;
    const status = remaining < 0 ? "Hedef aşımı" : "Kalan";
    progress.max = target;
    progress.value = kcal;
    values.textContent = `Hedef ${fmt(target)} · Alınan ${fmt(kcal)} · ${status} ${fmt(Math.abs(remaining))} kcal`;
  } else {
    values.textContent = `Alınan ${fmt(kcal)} kcal`;
  }
  const macros = [protein_g, carbs_g, fat_g];
  const names = ["Protein", "Karbonhidrat", "Yağ"];
  const labels = names.map((name, i) => `${name} ${fmt(macros[i])} g`);
  const legend = document.createElement("p");
  legend.textContent = labels.join(" · ");
  values.append(legend);
  const energy = [protein_g * 4, carbs_g * 4, fat_g * 9];
  const hasEnergy = energy.some(value => value > 0);
  document.getElementById("macros").parentElement.hidden = !hasEnergy;
  draw("macros", hasEnergy && {
    type: "pie",
    data: {
      labels,
      datasets: [{ data: energy, backgroundColor: ["#176b50", "#dd8626", "#546bbb"] }]
    },
    options: {
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom" },
        tooltip: { callbacks: { label: ctx => `${ctx.label} · ${fmt(ctx.raw)} kcal` } }
      }
    }
  });
}

export function weekly(days, target) {
  const labels = days.map(day => day.label);
  const values = days.map(day => day.kcal);
  document.getElementById("week-values").textContent = days
    .map(day => `${day.label} ${fmt(day.kcal)} kcal`).join(" · ") + (target ? ` · Günlük hedef ${fmt(target)} kcal` : "");
  draw("week", {
    type: "bar",
    data: {
      labels,
      datasets: [
        ...(target ? [{ label: "Hedef (kcal)", data: labels.map(() => target), type: "line",
          pointRadius: 0, borderColor: "#a44514", borderDash: [6, 4], borderWidth: 2 }] : []),
        { label: "Alınan (kcal)", data: values, backgroundColor: "#257453", borderRadius: 5 }
      ]
    },
    options: {
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true }, x: { grid: { display: false } } }
    }
  });
}
