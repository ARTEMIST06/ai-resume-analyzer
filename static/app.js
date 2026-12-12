"use strict";

const $ = (id) => document.getElementById(id);

const SAMPLE_RESUME = `Backend developer with 3 years of experience building Python and Flask
services. Built REST APIs backed by PostgreSQL, containerised with Docker,
and deployed on AWS. Comfortable with Git, Linux, unit testing with pytest,
and working in Agile teams. Also built small React dashboards.`;

const SAMPLE_JOB = `We are hiring a Python developer to build Flask and FastAPI services.
You will design REST APIs, work with PostgreSQL and Redis, and ship with
Docker and Kubernetes on AWS. Experience with CI/CD, unit testing, Git and
Agile delivery is required. Machine learning experience is a plus.`;

function fillChips(id, items, emptyText) {
  const ul = $(id);
  ul.innerHTML = "";
  const list = items.length ? items : [emptyText];
  for (const item of list) {
    const li = document.createElement("li");
    li.textContent = item;
    if (!items.length) li.className = "empty";
    ul.appendChild(li);
  }
}

function scoreLabel(score) {
  if (score >= 80) return "Strong match for this role.";
  if (score >= 50) return "Partial match — a few gaps to close.";
  return "Weak match — significant gaps for this role.";
}

async function analyze() {
  const resume = $("resume").value.trim();
  const job = $("job").value.trim();
  const error = $("error");
  error.textContent = "";
  if (!resume || !job) {
    error.textContent = "Please fill in both boxes first.";
    return;
  }
  const btn = $("analyze-btn");
  btn.disabled = true;
  btn.textContent = "Analyzing...";
  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ resume, job_description: job }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Analysis failed.");

    $("score").textContent = data.score + "%";
    $("score-bar").style.width = data.score + "%";
    $("score-label").textContent = scoreLabel(data.score);
    fillChips("matched-skills", data.matched_skills, "None matched");
    fillChips("missing-skills", data.missing_skills, "No missing skills");
    fillChips("matched-keywords", data.matched_keywords, "None");
    fillChips("missing-keywords", data.missing_keywords, "None");

    const suggestions = $("suggestions");
    suggestions.innerHTML = "";
    for (const tip of data.suggestions) {
      const li = document.createElement("li");
      li.textContent = tip;
      suggestions.appendChild(li);
    }
    $("results").hidden = false;
    $("results").scrollIntoView({ behavior: "smooth" });
  } catch (err) {
    error.textContent = err.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "Analyze match";
  }
}

$("analyze-btn").addEventListener("click", analyze);
$("sample-btn").addEventListener("click", () => {
  $("resume").value = SAMPLE_RESUME;
  $("job").value = SAMPLE_JOB;
});
