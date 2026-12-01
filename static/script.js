const chatContent = document.getElementById("chatContent");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const scrollLatestBtn = document.getElementById("scrollLatest");
const STORAGE_KEY = "careercompass_chat_v2";
const welcomeMarkup = chatContent.innerHTML;
let conversation = loadConversation();

function loadConversation() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(saved) ? saved.filter(x => x && ["user", "bot"].includes(x.role)) : [];
  } catch { return []; }
}
function saveConversation() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(conversation.slice(-60))); }
  catch (error) { console.warn("Could not save chat history:", error); }
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  }[ch]));
}
function isNearLatest() {
  return chatContent.scrollHeight - chatContent.scrollTop - chatContent.clientHeight < 100;
}
function updateScrollButton() {
  scrollLatestBtn.classList.toggle("visible", !isNearLatest() && chatContent.scrollHeight > chatContent.clientHeight);
}
function scrollToLatest() {
  chatContent.scrollTo({top: chatContent.scrollHeight, behavior: "smooth"});
}
chatContent.addEventListener("scroll", updateScrollButton);
scrollLatestBtn.addEventListener("click", scrollToLatest);

function renderMessage(item, persist = false) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${item.role}`;
  const label = document.createElement("div");
  label.className = "message-label";
  label.textContent = item.role === "user" ? "YOU" : "CAREER ASSISTANT";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = item.text || "";
  wrapper.append(label, bubble);

  (item.careers || []).forEach(career => {
    const card = document.createElement("div");
    card.className = "career-card";
    const skills = (career.skills || []).map(s => `<li>${escapeHtml(s)}</li>`).join("");
    const roadmap = (career.roadmap || []).map(s => `<li>${escapeHtml(s)}</li>`).join("");
    const matched = (career.matched || []).map(escapeHtml).join(", ");
    card.innerHTML = `<div class="match-label">CAREER PATH TO EXPLORE${matched ? ` · MATCHED: ${matched}` : ""}</div>
      <h3>${escapeHtml(career.name)}</h3><p>${escapeHtml(career.description)}</p>
      ${skills ? `<h4>Skills to build</h4><ul>${skills}</ul>` : ""}
      ${roadmap ? `<h4>Suggested roadmap</h4><ol>${roadmap}</ol>` : ""}`;
    wrapper.appendChild(card);
  });
  chatContent.appendChild(wrapper);
  chatContent.scrollTop = chatContent.scrollHeight;
  updateScrollButton();
  if (persist) { conversation.push(item); saveConversation(); }
}
function showWelcome() {
  chatContent.innerHTML = welcomeMarkup;
  updateScrollButton();
  bindSuggestions();
}
function restoreConversation() {
  if (!conversation.length) { showWelcome(); return; }
  chatContent.innerHTML = "";
  conversation.forEach(item => renderMessage(item));
}
async function sendMessage(text) {
  const message = String(text || "").trim();
  if (!message || sendBtn.disabled) return;
  renderMessage({role: "user", text: message}, true);
  messageInput.value = "";
  sendBtn.disabled = true;
  const oldButtonText = sendBtn.textContent;
  sendBtn.textContent = "…";
  const typing = document.createElement("div");
  typing.className = "message bot typing-message";
  typing.innerHTML = '<div class="message-label">CAREER ASSISTANT</div><div class="bubble">Thinking…</div>';
  chatContent.appendChild(typing);
  chatContent.scrollTop = chatContent.scrollHeight;
  updateScrollButton();
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message, history: conversation.slice(-12).map(x => ({role:x.role, text:x.text}))})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `Server error (${response.status})`);
    const reply = data.reply || {};
    const answer = {role: "bot", text: reply.text || "I couldn't create a response. Please try asking in another way.", careers: Array.isArray(reply.careers) ? reply.careers : []};
    typing.remove();
    renderMessage(answer, true);
  } catch (error) {
    typing.remove();
    renderMessage({role: "bot", text: `I couldn't get a response. ${error.message} Check the Flask terminal and your Gemini API key, then try again.`}, true);
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = oldButtonText;
    messageInput.focus();
  }
}
chatForm.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(messageInput.value);
});
function bindSuggestions() {
  document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => sendMessage(button.textContent));
  });
}
bindSuggestions();
clearBtn.addEventListener("click", () => {
  if (!confirm("Clear all previous chat messages?")) return;
  conversation = [];
  saveConversation();
  showWelcome();
  messageInput.focus();
});
restoreConversation();
