const API_BASE = "http://127.0.0.1:8000";

const form = document.getElementById("uploadForm");
const loading = document.getElementById("loading");
const resultCard = document.getElementById("result");
const scoreEl = document.getElementById("score");
const topkEl = document.getElementById("topk");
const presentEl = document.getElementById("present");
const missingEl = document.getElementById("missing");
const submitBtn = document.getElementById("submitBtn");

function fillList(el, items) {
  el.innerHTML = "";
  if (!items || items.length === 0) {
    el.innerHTML = "<li>–</li>";
    return;
  }
  items.forEach((t) => {
    const li = document.createElement("li");
    li.textContent = t;
    el.appendChild(li);
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const resume = document.getElementById("resume").files[0];
  const jd = document.getElementById("jd").files[0];
  if (!resume || !jd) return;

  const formData = new FormData();
  formData.append("resume", resume);
  formData.append("jd", jd);

  loading.classList.remove("hidden");
  submitBtn.disabled = true;
  resultCard.classList.add("hidden");

  try {
    const res = await fetch(`${API_BASE}/upload/`, {
      method: "POST",
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error (${res.status})`);
    }

    const data = await res.json();
    scoreEl.textContent = data.match_score_percent?.toFixed?.(2) ?? data.match_score_percent;

    fillList(topkEl, data.keywords?.checked_top_k);
    fillList(presentEl, data.keywords?.present);
    fillList(missingEl, data.keywords?.missing);

    resultCard.classList.remove("hidden");
  } catch (err) {
    alert(err.message || "Something went wrong");
  } finally {
    loading.classList.add("hidden");
    submitBtn.disabled = false;
  }
});
