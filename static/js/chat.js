const history = [];
const chatLog = document.getElementById("chat-log");
const chatInput = document.getElementById("chat-input");

function addMessage(role, text) {
  const box = document.createElement("div");
  box.className = "msg " + role;
  box.textContent = text;
  chatLog.appendChild(box);

  if (role === "assistant" && window.renderMathInElement) {
    renderMathInElement(box, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "$", right: "$", display: false },
      ],
    });
  }
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function drawPlot(plot) {
  const dark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  const res = await fetch("/api/graph", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      formulas: [plot.expression],
      xmin: plot.xmin,
      xmax: plot.xmax,
      dark,
    }),
  });
  const data = await res.json();
  if (!res.ok) {
    addMessage("assistant", "Could not draw the graph: " + data.error);
    return;
  }

  const container = document.getElementById("plot");
  if (!container) return;
  const img = document.createElement("img");
  img.src = data.result.image;
  img.alt = "y = " + plot.expression;
  container.replaceChildren(img);
}

async function send() {
  const text = chatInput.value.trim();
  if (!text) return;

  chatInput.value = "";
  history.push({ role: "user", content: text });
  addMessage("user", text);

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");

    history.push({ role: "assistant", content: data.reply });
    addMessage("assistant", data.reply);

    for (const plot of data.plots || []) {
      await drawPlot(plot);
    }
  } catch (error) {
    addMessage("assistant", "Sorry, something went wrong: " + error.message);
  }
}

document.getElementById("chat-send").addEventListener("click", send);
chatInput.addEventListener("keydown", function (e) {
  if (e.key === "Enter") send();
});
