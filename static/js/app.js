async function scoreResume() {
  const resume = document.getElementById("resume").value.trim();
  const jobDesc = document.getElementById("jobDesc").value.trim();
  const btn = document.getElementById("scoreBtn");
  const btnText = document.getElementById("btnText");
  const errorMsg = document.getElementById("errorMsg");

  errorMsg.style.display = "none";

  if (!resume || !jobDesc) {
    showError("Please paste both a resume and a job description.");
    return;
  }

  btn.disabled = true;
  btn.classList.add("loading");
  btnText.textContent = "Scoring...";

  try {
    const res = await fetch("/score-resume", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-api-key": "sk-resume-dinesh-001"
      },
      body: JSON.stringify({
        resume: resume,
        job_description: jobDesc
      })
    });

    const data = await res.json();

    if (!res.ok) {
      showError(data.detail || "Something went wrong.");
      return;
    }

    renderResult(data);

  } catch (err) {
    showError("Network error. Is the server running?");
  } finally {
    btn.disabled = false;
    btn.classList.remove("loading");
    btnText.textContent = "Score Resume";
  }
}

function renderResult(data) {
  document.getElementById("emptyState").style.display = "none";
  const card = document.getElementById("resultCard");
  card.style.display = "block";

  // Score ring animation
  const scoreNum = document.getElementById("scoreNum");
  const ringArc = document.getElementById("ringArc");
  const circumference = 264;
  const offset = circumference - (data.score / 100) * circumference;

  // Animate number
  let current = 0;
  const step = data.score / 40;
  const interval = setInterval(() => {
    current = Math.min(current + step, data.score);
    scoreNum.textContent = Math.round(current);
    if (current >= data.score) clearInterval(interval);
  }, 25);

  // Animate ring
  setTimeout(() => {
    ringArc.style.strokeDashoffset = offset;
    // Color by score
    if (data.score >= 80) ringArc.style.stroke = "#34d399";
    else if (data.score >= 60) ringArc.style.stroke = "#a78bfa";
    else if (data.score >= 40) ringArc.style.stroke = "#fbbf24";
    else ringArc.style.stroke = "#f87171";
  }, 100);

  // Grade badge
  const badge = document.getElementById("gradeBadge");
  badge.textContent = data.grade;
  badge.className = "grade-badge " + data.grade;

  // Summary
  document.getElementById("summaryText").textContent = data.summary;

  // Lists
  renderList("strengthsList", data.strengths);
  renderList("missingList", data.missing);
  renderList("tipsList", data.tips);
}

function renderList(id, items) {
  const ul = document.getElementById(id);
  ul.innerHTML = items.map(item => `<li>${item}</li>`).join("");
}

function showError(msg) {
  const el = document.getElementById("errorMsg");
  el.textContent = msg;
  el.style.display = "block";
}
