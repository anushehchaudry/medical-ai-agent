const form = document.getElementById("report-form");
const fileInput = document.getElementById("report-file");
const textInput = document.getElementById("report-text");
const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const agentsEl = document.getElementById("agents");

const setStatus = (message, isLoading = false) => {
  statusEl.textContent = message;
  statusEl.classList.toggle("loading", isLoading);
};

const clearAgents = () => {
  agentsEl.innerHTML = "";
};

const renderAgents = (agents) => {
  clearAgents();
  if (!agents) return;
  Object.entries(agents).forEach(([name, notes]) => {
    const card = document.createElement("div");
    card.className = "agent-card";

    const title = document.createElement("h4");
    title.textContent = name;

    const body = document.createElement("p");
    body.textContent = notes || "No response.";

    card.appendChild(title);
    card.appendChild(body);
    agentsEl.appendChild(card);
  });
};

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const hasFile = fileInput.files && fileInput.files.length > 0;
  const text = textInput.value.trim();

  if (!hasFile && !text) {
    setStatus("Please upload a file or paste a report.");
    return;
  }

  const formData = new FormData();
  if (hasFile) {
    formData.append("report_file", fileInput.files[0]);
  }
  if (text) {
    formData.append("report_text", text);
  }

  setStatus("Running analysis. This can take a minute...", true);
  resultEl.textContent = "";
  clearAgents();

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      body: formData,
    });

    const payload = await response.json();

    if (!response.ok || payload.status !== "success") {
      throw new Error(payload.message || "Analysis failed.");
    }

    setStatus("Analysis complete.");
    // Render markdown to HTML using `marked` (included in index.html)
    try {
      resultEl.innerHTML = marked.parse(
        payload.final_diagnosis || "No diagnosis returned."
      );
    } catch (err) {
      // Fallback to plain text if markdown parser not available
      resultEl.textContent =
        payload.final_diagnosis || "No diagnosis returned.";
    }
    renderAgents(payload.agent_reports);
  } catch (error) {
    setStatus("Something went wrong. Please try again.");
    resultEl.textContent = error.message;
  }
});
