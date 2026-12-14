const $ = id => document.getElementById(id);
const ic = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const SEND = ic("M12 19V5M6 11l6-6 6 6"), STOP = ic("M7 7h10v10H7z"), COPY = ic("M9 9h11v11H9zM5 15H4V4h11v1");
const MARK = `<svg aria-hidden="true"><use href="#logo"/></svg>`, WHO = `<div class="who">${MARK}Chitti</div>`, CHECK = ic("M5 12l5 5 9-10");
const PROMPTS = [
 ["Explain how a neural network learns", "A plain-language walkthrough", "M5 6h.01M5 18h.01M12 12h.01M19 12h.01M5 6l7 6-7 6M12 12h7"],
 ["Make me a 6-week AI study roadmap", "A longer, structured plan", "M4 6h16M4 12h11M4 18h7"],
 ["Suggest a beginner AI project", "Ideas you can finish and demo", "M4 20l4-1L19 8l-3-3L5 16z"],
 ["Help me debug a Python error", "Read a traceback step by step", "M8 8l-4 4 4 4M16 8l4 4-4 4"]
];

let data = { list: [{ id: "n", title: "New conversation", msgs: [] }], cur: "n" };
try {
 const s = JSON.parse(localStorage.getItem("chitti-v1"));
 if (s && Array.isArray(s.list) && s.list.length) data = s;
} catch (e) {}

const controllers = {};
let failNext = false, maxHistory = 20, toastT;
const cur = () => data.list.find(c => c.id === data.cur) || data.list[0];
const save = () => { try { localStorage.setItem("chitti-v1", JSON.stringify(data)); } catch (e) {} };
const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");

function md(t) {
 return t.split("```").map((part, i) => {
  if (i % 2) {
   const g = part.match(/^(\w+)\n/), code = (g ? part.slice(g[0].length) : part).trim();
   return `<div class="code"><div class="bar"><span>${g ? esc(g[1]) : "code"}</span><button class="act" data-code>${COPY}<span>Copy code</span></button></div><pre tabindex="0"><code>${esc(code)}</code></pre></div>`;
  }
  let out = "", list = "";
  const end = () => { if (list) out += `</${list}>`; list = ""; };
  for (const l of part.split("\n")) {
   const m = l.match(/^(-|\d+\.) (.*)/);
   if (m) {
    const tag = m[1] === "-" ? "ul" : "ol";
    if (list !== tag) { end(); out += `<${tag}>`; list = tag; }
    out += `<li>${inline(m[2])}</li>`;
    continue;
   }
   end();
   if (l.startsWith("### ")) out += `<h3>${inline(l.slice(4))}</h3>`;
   else if (l.trim()) out += `<p>${inline(l)}</p>`;
  }
  end();
  return out;
 }).join("");
}

function render(toLast) {
 const c = cur(), busy = !!controllers[c.id], last = c.msgs[c.msgs.length - 1];
 $("title").textContent = c.title;
 $("clear").disabled = !c.msgs.length;
 $("send").innerHTML = busy ? STOP : SEND;
 $("send").setAttribute("aria-label", busy ? "Stop reply" : "Send message");
 $("history").innerHTML = data.list.map(x => `<button data-id="${esc(String(x.id))}"${x.id === c.id ? ' aria-current="true"' : ""}>${esc(x.title)}</button>`).join("");
 let h = c.msgs.map((m, i) => m.r === "u"
  ? `<div class="user">${esc(m.t)}</div>`
  : `<article class="bot" aria-label="Chitti reply">${WHO}${md(m.t)}<button class="act" data-copy="${i}">${COPY}<span>Copy</span></button></article>`
 ).join("");
 if (!c.msgs.length) {
  h = `<section class="hello"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true">${document.querySelector("#logo").innerHTML}</svg><h2>What are you trying to figure out?</h2><p>Chitti helps students explore AI, learn technical ideas and shape projects. Start with a question or pick one below.</p><ul class="prompts">${PROMPTS.map((p, i) => `<li><button data-prompt="${i}">${ic(p[2])}<span>${p[0]}<small>${p[1]}</small></span></button></li>`).join("")}</ul></section>`;
 }
 if (busy) {
  h += `<div class="bot writing">${WHO}<div class="typing" role="status">Writing a reply…</div></div>`;
 } else if (last && last.r === "u") {
  h += `<div class="error${c.stopped ? " stopped" : ""}" role="alert"><strong>${c.stopped ? "You stopped this reply." : "No reply was received."}</strong><br>Your message is saved. Try sending it again.<br><button data-retry>Retry</button></div>`;
 }
 $("log").innerHTML = h;
 $("log").classList.toggle("empty", !c.msgs.length);
 idle();
 const s = $("scroll"), bots = $("log").querySelectorAll("article");
 if (toLast && bots.length) s.scrollTop += bots[bots.length - 1].getBoundingClientRect().top - s.getBoundingClientRect().top - 12;
 else s.scrollTop = c.msgs.length ? s.scrollHeight : 0;
}

function idle() {
 $("send").classList.toggle("idle", !controllers[cur().id] && !$("input").value.trim());
}

function play() {
 const l = $("log");
 l.classList.remove("enter");
 void l.offsetWidth;
 l.classList.add("enter");
}

function stop(id) {
 if (!controllers[id]) return;
 controllers[id].abort();
 delete controllers[id];
}

async function reply(c) {
 const last = c.msgs[c.msgs.length - 1];
 if (!last || last.r !== "u" || controllers[c.id]) return;
 c.stopped = false;
 const fail = failNext;
 failNext = false;

 const controller = new AbortController();
 controllers[c.id] = controller;
 render();

 if (fail) {
  let tId;
  try {
   await new Promise((resolve, reject) => {
    tId = setTimeout(resolve, 400);
    controller.signal.addEventListener("abort", () => {
     clearTimeout(tId);
     reject(new DOMException("Aborted", "AbortError"));
    }, { once: true });
   });
  } catch (err) {
   return;
  } finally {
   if (controllers[c.id] === controller) delete controllers[c.id];
   if (data.cur === c.id) render(false);
  }
  return;
 }

 const prior = c.msgs.slice(0, -1).slice(-maxHistory).map(m => ({
  role: m.r === "u" ? "user" : "assistant",
  content: m.t
 }));

 try {
  const res = await fetch("/api/chat", {
   method: "POST",
   headers: { "Content-Type": "application/json" },
   body: JSON.stringify({
    message: last.t,
    conversation_id: String(c.id),
    history: prior
   }),
   signal: controller.signal
  });
  let payload = null;
  try { payload = await res.json(); } catch (e) {}
  if (!res.ok || !payload || typeof payload.reply !== "string") {
   const errMsg = payload && payload.error && payload.error.message;
   if (errMsg) toast(errMsg);
   return;
  }
  if (controllers[c.id] === controller) delete controllers[c.id];
  c.msgs.push({ r: "a", t: payload.reply });
  save();
  if (data.cur === c.id) render(true);
 } catch (err) {
  if (err && err.name === "AbortError") return;
 } finally {
  if (controllers[c.id] === controller) delete controllers[c.id];
  const tail = c.msgs[c.msgs.length - 1];
  if (data.cur === c.id && tail && tail.r === "u") render(false);
 }
}

function send(text) {
 const c = cur(), t = text.trim();
 if (controllers[c.id]) return toast("Wait for this reply or stop it first");
 $("warn").hidden = !!t;
 $("box").classList.toggle("bad", !t);
 $("input").setAttribute("aria-invalid", !t);
 if (!t) return $("input").focus();
 if (!c.msgs.length) c.title = t.slice(0, 44);
 c.msgs.push({ r: "u", t });
 data.list = [c, ...data.list.filter(x => x !== c)];
 $("input").value = "";
 grow();
 save();
 reply(c);
 play();
}

function toast(t) {
 $("toast").textContent = t;
 clearTimeout(toastT);
 toastT = setTimeout(() => $("toast").textContent = "", 2500);
}

function grow() {
 const i = $("input");
 i.style.height = "auto";
 i.style.height = i.scrollHeight + "px";
}

function drawer(open) {
 $("side").classList.toggle("open", open);
 $("shade").hidden = !open;
 $("main").inert = open;
 $("menu").setAttribute("aria-expanded", open);
 if (open) setTimeout(() => $("close").focus(), 220);
}

async function copy(btn) {
 const code = "code" in btn.dataset;
 const text = code
  ? btn.closest(".code").querySelector("code").textContent
  : cur().msgs[btn.dataset.copy].t.replace(/\*\*|^### |```\w*\n?/gm, "");
 let ok = true;
 try { await navigator.clipboard.writeText(text); } catch (e) {
  const a = document.createElement("textarea");
  a.value = text;
  document.body.append(a);
  a.select();
  ok = document.execCommand("copy");
  a.remove();
 }
 if (!ok) return toast("Copy failed. Select the text and copy it manually.");
 btn.classList.add("done");
 btn.innerHTML = CHECK + "<span>Copied</span>";
 toast(code ? "Code copied" : "Reply copied");
 setTimeout(() => {
  btn.classList.remove("done");
  btn.innerHTML = COPY + `<span>${code ? "Copy code" : "Copy"}</span>`;
 }, 1800);
}

async function checkHealth() {
 const note = $("mode-note");
 try {
  const res = await fetch("/api/health");
  if (!res.ok) throw new Error("Health check failed");
  const d = await res.json();
  if (typeof d.max_history_messages === "number" && d.max_history_messages > 0) {
   maxHistory = d.max_history_messages;
  }
  if (d.mode === "live") {
   note.textContent = "Chitti can make mistakes. Verify important technical details.";
  } else {
   note.textContent = "Local Demonstration Mode: no AI API key configured. Replies are generated locally.";
  }
 } catch (e) {
  note.textContent = "Unable to reach server. Check your connection.";
 }
}

$("form").onsubmit = e => {
 e.preventDefault();
 const c = cur();
 if (controllers[c.id]) {
  stop(c.id);
  c.stopped = true;
  save();
  render();
 } else {
  send($("input").value);
 }
};

$("input").oninput = () => {
 grow();
 idle();
 $("warn").hidden = true;
 $("box").classList.remove("bad");
 $("input").removeAttribute("aria-invalid");
};

$("input").onkeydown = e => {
 if (e.key === "Enter" && !e.shiftKey && !e.isComposing && !matchMedia("(pointer:coarse)").matches) {
  e.preventDefault();
  send($("input").value);
 }
};

$("log").onclick = e => {
 const b = e.target.closest("button");
 if (!b) return;
 if (b.dataset.prompt) send(PROMPTS[b.dataset.prompt][0]);
 else if (b.dataset.copy || "code" in b.dataset) copy(b);
 else if ("retry" in b.dataset) reply(cur());
};

$("history").onclick = e => {
 const b = e.target.closest("button");
 if (!b) return;
 data.cur = b.dataset.id;
 save();
 drawer(false);
 render();
 play();
};

$("new").onclick = () => {
 let c = data.list.find(x => !x.msgs.length);
 if (!c) {
  c = { id: String(Date.now()), title: "New conversation", msgs: [] };
  data.list.unshift(c);
 }
 data.cur = c.id;
 save();
 drawer(false);
 render();
 play();
 $("input").focus();
};

$("clear").onclick = () => {
 $("confirm").returnValue = "";
 $("confirm").showModal();
};

$("confirm").onclose = () => {
 if ($("confirm").returnValue !== "yes") return;
 const c = cur();
 stop(c.id);
 c.msgs = [];
 c.title = "New conversation";
 c.stopped = false;
 save();
 render();
 toast("Conversation cleared");
};

$("fail").onclick = () => {
 failNext = true;
 drawer(false);
 toast("Your next message will show the error state");
};

$("menu").onclick = () => drawer(true);
$("close").onclick = $("shade").onclick = () => { drawer(false); $("menu").focus(); };
document.onkeydown = e => {
 if (e.key === "Escape" && $("side").classList.contains("open")) {
  drawer(false);
  $("menu").focus();
 }
};
matchMedia("(max-width:760px)").onchange = () => drawer(false);
if (window.visualViewport) {
 visualViewport.onresize = () => {
  if (visualViewport.scale === 1) $("app").style.height = visualViewport.height + "px";
 };
}

render();
checkHealth();
