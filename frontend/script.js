const API_BASE = "http://127.0.0.1:8000";

const money = (n) => {
  const v = Number(n) || 0;
  return (v < 0 ? "-" : "") + "₹" + Math.abs(v).toLocaleString("en-IN", { maximumFractionDigits: 0 });
};

let categoryChart, trendChart;

async function api(path, options = {}) {
  const res = await fetch(API_BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`API error ${res.status} on ${path}`);
  return res.json();
}

async function loadSummary() {
  const s = await api("/insights/summary");
  document.getElementById("totalBalance").textContent = money(s.total_balance);
  document.getElementById("monthIncome").textContent = money(s.monthly_income);
  document.getElementById("monthExpenses").textContent = money(s.monthly_expenses);
}

async function loadCategoryChart() {
  const data = await api("/insights/category-breakdown");
  const ctx = document.getElementById("categoryChart");
  const labels = data.map((d) => d.category);
  const values = data.map((d) => d.amount);
  const palette = ["#1F6F54", "#B54A34", "#8A7148", "#3F6C86", "#7A5C7A", "#A08C4B", "#4B7A6E", "#9C5B3E"];

  if (categoryChart) categoryChart.destroy();
  categoryChart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: labels.length ? labels : ["No spending yet"],
      datasets: [{
        data: values.length ? values : [1],
        backgroundColor: values.length ? palette : ["#DEDACE"],
        borderWidth: 0,
      }],
    },
    options: {
      plugins: { legend: { position: "bottom", labels: { font: { family: "Inter" } } } },
    },
  });
}

async function loadTrendChart() {
  const data = await api("/insights/monthly-trend?months=6");
  const ctx = document.getElementById("trendChart");
  const labels = data.map((d) => d.month);
  const income = data.map((d) => d.income);
  const expenses = data.map((d) => d.expenses);

  if (trendChart) trendChart.destroy();
  trendChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: labels.length ? labels : ["This month"],
      datasets: [
        { label: "Income", data: income.length ? income : [0], backgroundColor: "#1F6F54" },
        { label: "Expenses", data: expenses.length ? expenses : [0], backgroundColor: "#B54A34" },
      ],
    },
    options: {
      plugins: { legend: { position: "bottom", labels: { font: { family: "Inter" } } } },
      scales: { y: { beginAtZero: true } },
    },
  });
}

async function loadSuggestions() {
  const suggestions = await api("/insights/suggestions");
  const list = document.getElementById("suggestionsList");
  list.innerHTML = "";
  if (!suggestions.length) {
    list.innerHTML = '<li class="empty">Nothing to flag this month — spending looks steady.</li>';
    return;
  }
  suggestions.forEach((s) => {
    const li = document.createElement("li");
    li.textContent = s.message;
    list.appendChild(li);
  });
}

async function loadTransactions() {
  const rows = await api("/transactions?limit=25");
  const body = document.getElementById("txnBody");
  body.innerHTML = "";
  if (!rows.length) {
    body.innerHTML = '<tr><td colspan="5" class="empty">No entries yet.</td></tr>';
    return;
  }
  rows.forEach((t) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${t.date}</td>
      <td>${t.description}</td>
      <td>${t.category}</td>
      <td class="num ${t.amount < 0 ? "negative" : "positive"}">${money(t.amount)}</td>
      <td><button class="del-btn" data-id="${t.id}">remove</button></td>
    `;
    body.appendChild(tr);
  });
  body.querySelectorAll(".del-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/transactions/${btn.dataset.id}`, { method: "DELETE" });
      refreshAll();
    });
  });
}

async function refreshAll() {
  await Promise.all([
    loadSummary(),
    loadCategoryChart(),
    loadTrendChart(),
    loadSuggestions(),
    loadTransactions(),
  ]);
}

document.getElementById("txnForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    date: document.getElementById("fDate").value,
    description: document.getElementById("fDescription").value,
    amount: parseFloat(document.getElementById("fAmount").value),
  };
  const category = document.getElementById("fCategory").value.trim();
  if (category) payload.category = category;

  await api("/transactions", { method: "POST", body: JSON.stringify(payload) });
  e.target.reset();
  refreshAll();
});

// Default the date field to today for convenience.
document.getElementById("fDate").valueAsDate = new Date();

refreshAll().catch((err) => {
  console.error(err);
  document.querySelector("main").insertAdjacentHTML(
    "afterbegin",
    `<p style="color:#B54A34">Couldn't reach the API at ${API_BASE}. Make sure the backend is running (see README.md).</p>`
  );
});
