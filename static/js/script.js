const $ = (id) => document.getElementById(id);
let currentAnalysis = null;

const escapeText = (value) => String(value ?? "");
function addTextItem(list, text, className = "") {
  const li = document.createElement("li");
  if (className) li.className = className;
  li.textContent = text;
  list.appendChild(li);
}

function renderAnalysis(data) {
  currentAnalysis = data;
  $("confirmedList").replaceChildren();
  $("unclearList").replaceChildren();
  $("missingList").replaceChildren();
  $("questionsList").replaceChildren();
  $("checklistList").replaceChildren();

  data.confirmed.forEach(item => addTextItem($("confirmedList"), item.requirement));
  if (!data.confirmed.length) addTextItem($("confirmedList"), "No clearly actionable requirements detected.");

  data.unclear.forEach(item => {
    const li = document.createElement("li");
    const title = document.createElement("strong");
    title.textContent = item.requirement;
    const note = document.createElement("p");
    note.textContent = item.suggestion;
    li.append(title, note);
    $("unclearList").appendChild(li);
  });
  if (!data.unclear.length) addTextItem($("unclearList"), "No obvious vague terms detected.");

  data.missing.forEach(item => addTextItem($("missingList"), item.field));
  if (!data.missing.length) addTextItem($("missingList"), "No standard information gaps detected.");

  data.questions.forEach((item, index) => {
    const wrapper = document.createElement("div");
    wrapper.className = "question";
    const label = document.createElement("label");
    label.htmlFor = item.id;
    label.textContent = item.question;
    const input = document.createElement("textarea");
    input.id = item.id;
    input.dataset.question = item.question;
    input.dataset.related = item.related_to;
    input.rows = 2;
    input.placeholder = "Your answer (optional)";
    wrapper.append(label, input);
    $("questionsList").appendChild(wrapper);
  });

  data.checklist.forEach(item => {
    const label = document.createElement("label");
    label.className = "check-item";
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = true;
    input.dataset.task = item.task;
    const span = document.createElement("span");
    span.textContent = item.task;
    label.append(input, span);
    $("checklistList").appendChild(label);
  });
  $("emptyChecklist").hidden = data.checklist.length !== 0;

  const counts = [
    ["Clear", data.confirmed.length],
    ["Clarify", data.unclear.length],
    ["Missing", data.missing.length],
    ["Questions", data.questions.length]
  ];
  $("summary").replaceChildren();
  counts.forEach(([label, count]) => {
    const card = document.createElement("div");
    card.className = "summary-card";
    const number = document.createElement("strong");
    number.textContent = count;
    const caption = document.createElement("span");
    caption.textContent = label;
    card.append(number, caption);
    $("summary").appendChild(card);
  });
  $("methodNote").textContent = data.method;
  $("results").hidden = false;
}

$("projectRequest").addEventListener("input", () => {
  $("charCount").textContent = `${$("projectRequest").value.length.toLocaleString()} / 10,000`;
});

$("analyzeBtn").addEventListener("click", async () => {
  const requestText = $("projectRequest").value.trim();
  if (requestText.length < 20) {
    $("message").textContent = "Please enter at least 20 characters.";
    $("message").className = "message error";
    return;
  }
  const button = $("analyzeBtn");
  button.disabled = true;
  button.textContent = "Reviewing…";
  $("message").textContent = "Checking the request…";
  $("message").className = "message";
  $("results").hidden = true;
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({project_request: requestText})
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Unable to analyze this request.");
    renderAnalysis(payload.analysis);
    $("message").textContent = "Review ready. Check the findings below.";
    $("message").className = "message success";
  } catch (error) {
    $("message").textContent = error.message;
    $("message").className = "message error";
  } finally {
    button.disabled = false;
    button.innerHTML = 'Review request <span aria-hidden="true">→</span>';
  }
});

$("editRequestBtn").addEventListener("click", () => {
  $("results").hidden = true;
  $("projectRequest").focus();
});

$("generateBtn").addEventListener("click", () => {
  if (!currentAnalysis) return;
  const approved = [...$("checklistList").querySelectorAll('input[type="checkbox"]:checked')]
    .map(input => input.dataset.task);
  const answers = [...$("questionsList").querySelectorAll("textarea")]
    .filter(input => input.value.trim())
    .map(input => `- **${input.dataset.question}**\n  ${input.value.trim()}`);
  const unclear = currentAnalysis.unclear.map(item => `- ${item.requirement}\n  - Clarification needed: ${item.suggestion}`);
  const missing = currentAnalysis.missing.map(item => `- ${item.field}`);
  const brief = [
    "# Project Brief",
    "",
    "## Original request",
    currentAnalysis.original_request,
    "",
    "## Approved scope",
    ...(approved.length ? approved.map(item => `- [ ] ${item}`) : ["No deliverables approved yet."]),
    "",
    "## Clarifications and decisions",
    ...(answers.length ? answers : ["No answers provided yet."]),
    "",
    "## Items requiring follow-up",
    ...(unclear.length ? unclear : ["No unclear statements were detected."]),
    "",
    "## Information to confirm",
    ...(missing.length ? missing : ["No standard information gaps were detected."]),
    "",
    "## Review note",
    "This brief was assembled from a rule-based analysis and human review. Confirm scope, estimates, constraints, and acceptance criteria with the client before treating it as an agreement."
  ].join("\n");
  $("finalBrief").value = brief;
  $("briefArea").hidden = false;
  $("copyMessage").textContent = "";
  $("briefArea").scrollIntoView({behavior: "smooth", block: "start"});
});

$("copyBtn").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("finalBrief").value);
    $("copyMessage").textContent = "Brief copied to clipboard.";
    $("copyMessage").className = "message success";
  } catch {
    $("finalBrief").select();
    $("copyMessage").textContent = "Clipboard access was blocked. Select and copy the text manually.";
    $("copyMessage").className = "message error";
  }
});

$("downloadBtn").addEventListener("click", () => {
  const blob = new Blob([$("finalBrief").value], {type: "text/markdown;charset=utf-8"});
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "briefready-project-brief.md";
  link.click();
  URL.revokeObjectURL(url);
});
