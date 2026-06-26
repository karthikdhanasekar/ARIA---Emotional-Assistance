// chat.js — Aria chat UI with voice input and emotional speech output

(function () {
  "use strict";

  // ── DOM refs ────────────────────────────────────────────────────────────────
  const chatMessages   = document.getElementById("chatMessages");
  const chatForm       = document.getElementById("chatForm");
  const userInput      = document.getElementById("userInput");
  const sendBtn        = document.getElementById("sendBtn");
  const clearBtn       = document.getElementById("clearBtn");
  const statusLabel    = document.getElementById("statusLabel");
  const micBtn         = document.getElementById("micBtn");
  const voiceToggleBtn = document.getElementById("voiceToggleBtn");
  const speakingBar    = document.getElementById("speakingBar");
  const stopSpeakBtn   = document.getElementById("stopSpeakBtn");

  let typingBubble = null;
  let voiceEnabled = true;          // speech output on/off
  let isListening  = false;         // mic state

  // ── Emotion → voice profile mapping ────────────────────────────────────────
  // Each emotion maps to speech parameters that make Aria sound different.
  // Rate: speed (0.5–2.0), Pitch: tone (0–2), Volume: loudness (0–1)
  const VOICE_PROFILES = {
    sadness:        { rate: 0.82, pitch: 0.85, volume: 0.85 },
    grief:          { rate: 0.78, pitch: 0.80, volume: 0.80 },
    loneliness:     { rate: 0.85, pitch: 0.88, volume: 0.85 },
    anxiety:        { rate: 1.05, pitch: 1.10, volume: 0.95 },
    anger:          { rate: 1.10, pitch: 0.92, volume: 1.00 },
    frustration:    { rate: 1.05, pitch: 0.95, volume: 0.95 },
    happiness:      { rate: 1.08, pitch: 1.20, volume: 1.00 },
    pride:          { rate: 1.05, pitch: 1.15, volume: 1.00 },
    personal_positive: { rate: 1.06, pitch: 1.12, volume: 1.00 },
    burnout:        { rate: 0.80, pitch: 0.85, volume: 0.80 },
    heartbreak:     { rate: 0.82, pitch: 0.85, volume: 0.85 },
    self_doubt:     { rate: 0.85, pitch: 0.90, volume: 0.85 },
    crisis:         { rate: 0.88, pitch: 0.90, volume: 0.90 },
    neutral:        { rate: 0.95, pitch: 1.00, volume: 1.00 },
    groq:           { rate: 0.95, pitch: 1.00, volume: 1.00 },
  };

  // ── Speech synthesis setup ──────────────────────────────────────────────────
  const synth = window.speechSynthesis;
  let ariaVoice = null;

  function loadVoices() {
    const voices = synth.getVoices();
    // prefer a female English voice — natural-sounding ones
    const preferred = [
      "Google UK English Female",
      "Microsoft Zira Desktop",
      "Microsoft Hazel Desktop",
      "Google US English",
      "Samantha",
      "Victoria",
      "Karen",
    ];
    for (const name of preferred) {
      const v = voices.find(v => v.name === name);
      if (v) { ariaVoice = v; return; }
    }
    // fallback: first English female voice
    ariaVoice = voices.find(v => v.lang.startsWith("en") && v.name.toLowerCase().includes("female"))
             || voices.find(v => v.lang.startsWith("en"))
             || voices[0]
             || null;
  }

  // voices load async in some browsers
  loadVoices();
  if (synth.onvoiceschanged !== undefined) {
    synth.onvoiceschanged = loadVoices;
  }

  function stripMarkdown(text) {
    // remove markdown before speaking — don't say "asterisk asterisk"
    return text
      .replace(/\*\*(.+?)\*\*/g, "$1")
      .replace(/__(.+?)__/g, "$1")
      .replace(/\*(.+?)\*/g, "$1")
      .replace(/#\w+/g, "")          // remove intent badges
      .replace(/\[.*?\]/g, "")       // remove links
      .replace(/\s+/g, " ")
      .trim();
  }

  function speakText(text, emotion) {
    if (!voiceEnabled || !synth) return;

    // cancel any current speech
    synth.cancel();

    const cleanText = stripMarkdown(text);
    if (!cleanText) return;

    const profile = VOICE_PROFILES[emotion] || VOICE_PROFILES["neutral"];
    const utterance = new SpeechSynthesisUtterance(cleanText);

    if (ariaVoice) utterance.voice = ariaVoice;
    utterance.rate   = profile.rate;
    utterance.pitch  = profile.pitch;
    utterance.volume = profile.volume;
    utterance.lang   = "en-US";

    // show speaking bar while talking
    utterance.onstart = () => {
      speakingBar.hidden = false;
      speakingBar.removeAttribute("aria-hidden");
    };
    utterance.onend = () => {
      speakingBar.hidden = true;
      speakingBar.setAttribute("aria-hidden", "true");
    };
    utterance.onerror = () => {
      speakingBar.hidden = true;
      speakingBar.setAttribute("aria-hidden", "true");
    };

    synth.speak(utterance);
  }

  // stop speaking button
  stopSpeakBtn.addEventListener("click", () => {
    synth.cancel();
    speakingBar.hidden = true;
  });

  // voice toggle button
  voiceToggleBtn.addEventListener("click", () => {
    voiceEnabled = !voiceEnabled;
    voiceToggleBtn.textContent = voiceEnabled ? "🔊" : "🔇";
    voiceToggleBtn.setAttribute("aria-pressed", voiceEnabled.toString());
    voiceToggleBtn.title = voiceEnabled ? "Mute Aria's voice" : "Unmute Aria's voice";
    if (!voiceEnabled) synth.cancel();
  });

  // ── Speech recognition (voice input) ───────────────────────────────────────
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  let recognition = null;

  if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.continuous = false;
    recognition.interimResults = true;

    recognition.onstart = () => {
      isListening = true;
      micBtn.classList.add("mic-active");
      micBtn.title = "Listening... click to stop";
      statusLabel.textContent = "Listening...";
      statusLabel.style.color = "#a78bfa";
    };

    recognition.onresult = (event) => {
      let interimTranscript = "";
      let finalTranscript = "";

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript;
        } else {
          interimTranscript += transcript;
        }
      }

      // show interim text while speaking
      userInput.value = finalTranscript || interimTranscript;
      autoResize();
    };

    recognition.onend = () => {
      isListening = false;
      micBtn.classList.remove("mic-active");
      micBtn.title = "Click to speak";
      statusLabel.textContent = "Online";
      statusLabel.style.color = "";

      // auto-send if there's final text
      const text = userInput.value.trim();
      if (text) {
        setTimeout(() => {
          chatForm.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
        }, 300);
      }
    };

    recognition.onerror = (event) => {
      isListening = false;
      micBtn.classList.remove("mic-active");
      statusLabel.textContent = "Online";
      statusLabel.style.color = "";

      if (event.error === "not-allowed") {
        appendMessage("bot",
          "Microphone access was denied. Please allow mic access in your browser settings.",
          null);
      } else if (event.error !== "no-speech" && event.error !== "aborted") {
        console.warn("Speech recognition error:", event.error);
      }
    };

    micBtn.addEventListener("click", () => {
      if (isListening) {
        recognition.stop();
      } else {
        // stop Aria speaking so she doesn't echo herself into the mic
        synth.cancel();
        userInput.value = "";
        try {
          recognition.start();
        } catch (e) {
          // already started
        }
      }
    });

  } else {
    // browser doesn't support speech recognition
    micBtn.style.display = "none";
    micBtn.disabled = true;
  }

  // ── Text input helpers ──────────────────────────────────────────────────────
  function autoResize() {
    userInput.style.height = "auto";
    userInput.style.height = Math.min(userInput.scrollHeight, 140) + "px";
  }

  userInput.addEventListener("input", autoResize);

  userInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      chatForm.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
    }
  });

  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  // ── Markdown rendering ──────────────────────────────────────────────────────
  function renderText(text) {
    text = text.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    text = text.replace(/__(.+?)__/g, "<strong>$1</strong>");
    text = text.replace(/\*(.+?)\*/g, "<em>$1</em>");

    const lines = text.split("\n");
    const rendered = lines.map(line => {
      const trimmed = line.trim();
      if (trimmed.startsWith("•") || trimmed.startsWith("-")) {
        return `<span class="msg-line bullet">${trimmed}</span>`;
      }
      if (trimmed === "") return `<br/>`;
      return `<span class="msg-line">${trimmed}</span>`;
    });
    return rendered.join("\n");
  }

  // ── Message rendering ───────────────────────────────────────────────────────
  function appendMessage(role, text, intent) {
    const wrapper = document.createElement("div");
    wrapper.className = `message ${role === "user" ? "user-message" : "bot-message"}`;
    wrapper.setAttribute("role", "article");

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = role === "user" ? "🧑" : "🤖";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerHTML = renderText(text);

    // emotion tag on bot messages
    if (role === "bot" && intent && intent !== "groq" && intent !== "unknown"
        && intent !== "greeting" && intent !== "farewell") {
      const badge = document.createElement("span");
      badge.className = "intent-badge";
      badge.textContent = `#${intent}`;
      bubble.appendChild(badge);
    }

    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    chatMessages.appendChild(wrapper);
    scrollToBottom();
    return wrapper;
  }

  // ── Typing indicator ────────────────────────────────────────────────────────
  function showTyping() {
    if (typingBubble) return;
    typingBubble = document.createElement("div");
    typingBubble.className = "message bot-message typing-row";
    typingBubble.setAttribute("aria-hidden", "true");

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = "🤖";

    const bubble = document.createElement("div");
    bubble.className = "bubble typing-bubble";
    bubble.innerHTML = `<span class="dot"></span><span class="dot"></span><span class="dot"></span>`;

    typingBubble.appendChild(avatar);
    typingBubble.appendChild(bubble);
    chatMessages.appendChild(typingBubble);
    scrollToBottom();
  }

  function hideTyping() {
    if (typingBubble) {
      typingBubble.remove();
      typingBubble = null;
    }
  }

  // ── UI busy state ───────────────────────────────────────────────────────────
  function setBusy(busy) {
    sendBtn.disabled = busy;
    userInput.disabled = busy;
    if (micBtn && !busy) micBtn.disabled = false;
    if (micBtn && busy)  micBtn.disabled = true;

    if (busy) {
      statusLabel.textContent = "Typing...";
      statusLabel.style.color = "#f59e0b";
    } else {
      statusLabel.textContent = "Online";
      statusLabel.style.color = "";
    }
  }

  // ── Send message ────────────────────────────────────────────────────────────
  chatForm.addEventListener("submit", async function (e) {
    e.preventDefault();

    const message = userInput.value.trim();
    if (!message) return;

    // stop Aria speaking before user sends
    synth.cancel();

    appendMessage("user", message, null);

    userInput.value = "";
    userInput.style.height = "auto";
    autoResize();

    showTyping();
    setBusy(true);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });

      if (!res.ok) throw new Error(`server error ${res.status}`);

      const data = await res.json();
      hideTyping();
      appendMessage("bot", data.response, data.intent);

      // speak Aria's response with emotion-aware voice
      speakText(data.response, data.emotion || data.intent || "neutral");

    } catch (err) {
      hideTyping();
      const errMsg = err.message.includes("Failed to fetch")
        ? "Can't reach the server. Is the Flask app running?"
        : `Error: ${err.message}`;
      appendMessage("bot", errMsg, null).classList.add("error-message");

    } finally {
      setBusy(false);
      userInput.focus();
    }
  });

  // ── Clear chat ──────────────────────────────────────────────────────────────
  clearBtn.addEventListener("click", async function () {
    synth.cancel();
    try { await fetch("/api/clear", { method: "POST" }); } catch (_) {}
    hideTyping();

    const allMessages = chatMessages.querySelectorAll(".message");
    allMessages.forEach((msg, i) => { if (i > 0) msg.remove(); });

    appendMessage("bot", "Cleared. Fresh start.", null);
  });

  userInput.focus();

})();
