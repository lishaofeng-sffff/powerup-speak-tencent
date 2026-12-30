/**
 * PowerUp Speak — Frontend Application Logic
 * - 10 Power Up Level 2-3 scenes with fresh passage switching on every refresh & tap
 * - Chinese Free UK TTS playback (MeloTTS EN-BR / CosyVoice / Youdao UK type=1 + en-GB fallback)
 * - Real microphone recording + Web Audio DSP + Web Speech alignment (Words, Pronunciation, Intonation)
 * - Exact star thresholds (95%+ 5 stars, 85%+ 4 stars, 70%+ 3 stars, 60%+ 2 stars, <60%/<50% 1 star + Try Again)
 * - Friend PK Arena with URL challenge sharing & downloadable vector-drawn PNG PK Card
 */

(() => {
  "use strict";

  const PEER_RIVALS = [
    { id: "oliver", name: "Oliver", city: "London", score: 88, stars: 4, dims: { words: 90, pronunciation: 87, intonation: 86 } },
    { id: "chloe", name: "Chloe", city: "Shanghai", score: 94, stars: 4, dims: { words: 96, pronunciation: 93, intonation: 92 } },
    { id: "leo", name: "Leo", city: "Beijing", score: 81, stars: 3, dims: { words: 84, pronunciation: 80, intonation: 78 } },
    { id: "sophie", name: "Sophie", city: "Oxford", score: 96, stars: 5, dims: { words: 98, pronunciation: 95, intonation: 94 } },
  ];

  const state = {
    scenes: [],
    engines: [],
    minimaxInfo: null,
    voiceProfiles: [
      { id: "eva", label: "Eva · Radiant Teen", desc: "Natural, bright teenage girl voice — crisp flow & lively energy (Default)", minimax_voice_id: "English_radiant_girl" },
      { id: "radiant", label: "Chloe · UK Bright Teen", desc: "Custom British 15yo girl — natural, light & cheerful London accent", minimax_voice_id: "powerup_uk_teen_girl_v1" },
      { id: "playful", label: "Bella · Playful Teen", desc: "Playful, sparkling teenage girl voice — bouncy rhythm & lively story tone", minimax_voice_id: "English_PlayfulGirl" },
      { id: "lovely", label: "Lily · Sweet Teen", desc: "Sweet, gentle teenage girl voice — calm clarity & warm storytelling", minimax_voice_id: "English_LovelyGirl" },
    ],
    asrStatus: null,
    activeScene: "travel",
    seenByScene: {},
    passage: null,
    difficultyMode: "normal", // "normal" = 2 sentences, "hard" = 3 sentences
    speed: 1.0,
    voiceProfile: "eva",
    customBrowserVoiceName: "",
    isPlaying: false,
    playSessionId: 0,
    activeAudioEl: null,
    activeEngineLabel: "Eva · 1.0x",
    playbackCtrl: { activeId: null, status: "idle" }, // status: idle | playing | paused
    refAudioDurationByKey: {},

    // Recording & audio analysis
    isRecording: false,
    mediaRecorder: null,
    mediaStream: null,
    audioCtx: null,
    analyser: null,
    recordedChunks: [],
    recordedBlob: null,
    recordedBlobUrl: null,
    recordedAudioEl: null,
    peerAudioEl: null,
    recognition: null,
    spokenFinal: "",
    spokenInterim: "",
    spokenConfidences: [],
    recStartMs: 0,
    recTimerInterval: null,
    waveAnimFrame: null,
    micPeakEnergy: 0,

    // Evaluation
    lastResult: null,
    lastSpokenText: "",
    lastDurationSec: 0,
    scoreSaved: false,
    lastCurves: { uk: [], user: [] },
    selectedKeyword: null,

    // Player, Auth, PK & Live Leaderboard
    authUser: null,
    playerName: "Doremi",
    selectedRivalId: "oliver",
    incomingChallenge: null,
    pendingPkId: "",
    allPublicAttempts: [],
    sceneLeaderboard: [],
    lastShareUrl: "",
  };

  const $ = (id) => document.getElementById(id);

  // ---------- Icon Hydration (Zero Emojis) ----------

  function hydrateStaticIcons() {
    const I = window.Icons;
    $("brandMarkIcon").innerHTML = `<span class="icon">${I.soundSpark}</span>`;
    $("profileUserIcon").innerHTML = I.user;
    $("pkBannerTrophyIcon").innerHTML = I.trophy;
    $("pkDismissBtn").innerHTML = `<span class="icon">${I.close}</span>`;
    $("keywordPlayIcon").innerHTML = I.speaker;
    $("listenBtnIcon").innerHTML = I.speaker;
    if ($("difficultyModeIcon")) $("difficultyModeIcon").innerHTML = I.bolt;
    $("switchBtnIcon").innerHTML = I.refresh;
    $("recordBtnIcon").innerHTML = I.mic;
    $("demoHighIcon").innerHTML = I.bolt;
    $("demoRetryIcon").innerHTML = I.wave;
    $("retryBtnIcon").innerHTML = I.refresh;
    $("compareUkIcon").innerHTML = I.speaker;
    $("compareMineIcon").innerHTML = I.playTriangle;
    if ($("compareBothIcon")) $("compareBothIcon").innerHTML = I.wave;
    $("pkTrophyIcon").innerHTML = I.trophy;
    $("pkRivalPlayIcon").innerHTML = I.playTriangle;
    $("sharePkIcon").innerHTML = I.share;
    $("previewPkIcon").innerHTML = I.bolt;
    $("closeShareModal").innerHTML = `<span class="icon">${I.close}</span>`;
    $("copyLinkIcon").innerHTML = I.copy;
    $("downloadPosterIcon").innerHTML = I.download;
    $("nativeShareIcon").innerHTML = I.share;
    $("closeProfileModal").innerHTML = `<span class="icon">${I.close}</span>`;
    $("saveProfileIcon").innerHTML = I.check;
    $("closeEngineModal").innerHTML = `<span class="icon">${I.close}</span>`;
  }

  // ---------- Toast Helper ----------

  let toastTimeout = null;
  function showToast(message) {
    const el = $("toast");
    el.textContent = message;
    el.classList.add("is-visible");
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => el.classList.remove("is-visible"), 2600);
  }

  // ---------- Scene Navigation & Passage Loading ----------

  function updateAuthButton() {
    const btn = $("authBtn");
    const label = $("authBtnLabel");
    if (!btn || !label) return;
    if (state.authUser) {
      btn.classList.add("is-signed-in");
      label.textContent = "Sign Out";
      btn.setAttribute("aria-label", "Sign out");
    } else {
      btn.classList.remove("is-signed-in");
      label.textContent = "Sign in with Google";
      btn.setAttribute("aria-label", "Sign in with Google");
    }
  }

  function syncSpeedButtons() {
    document.querySelectorAll(".speed-btn").forEach((b) => {
      b.setAttribute("aria-pressed", String(Number(b.dataset.speed) === state.speed));
    });
  }

  function formatVoicePillLabel() {
    const activeProf =
      state.voiceProfiles.find((p) => p.id === state.voiceProfile) || state.voiceProfiles[0];
    const shortName = activeProf ? activeProf.label.split("·")[0].trim() : "Eva";
    return `${shortName} · ${state.speed}x`;
  }

  function bindFirebaseSync() {
    const fb = window.PowerUpFirebase;
    if (!fb) return;

    fb.onAuthChange(async (user, profile) => {
      state.authUser = user || null;
      updateAuthButton();
      if (profile) {
        if (profile.displayName) {
          state.playerName = String(profile.displayName).slice(0, 18);
          updatePlayerDisplays();
        }
        if (profile.voiceProfile && ["eva", "radiant", "playful", "lovely"].includes(profile.voiceProfile)) {
          state.voiceProfile = profile.voiceProfile;
        }
        if (Number(profile.speed) === 0.8 || Number(profile.speed) === 1.0) {
          state.speed = Number(profile.speed);
          syncSpeedButtons();
        }
        updateEngineBadge(formatVoicePillLabel());
        renderEngineList();
      }
      if (user && state.pendingPkId) {
        const pkId = state.pendingPkId;
        state.pendingPkId = "";
        try {
          const pkData = await fb.fetchPkChallenge(pkId);
          if (pkData && pkData.sentences && pkData.sentences.length) {
            applyIncomingChallengeData(pkData);
          }
        } catch {}
      }
      renderPkArena();
    });

    fb.onAttemptsChange((items) => {
      state.allPublicAttempts = Array.isArray(items) ? items : [];
      state.sceneLeaderboard = state.allPublicAttempts.filter(
        (e) => e.scene_id === state.activeScene
      );
      renderLeaderboard();
    });

    fb.onPkEntriesChange((entries) => {
      if (state.incomingChallenge && state.incomingChallenge.id) {
        state.incomingChallenge.attempts = Array.isArray(entries) ? entries : [];
        renderLeaderboard();
      }
    });
  }

  async function initApp() {
    hydrateStaticIcons();
    updatePlayerDisplays();
    updateAuthButton();
    bindEvents();
    bindFirebaseSync();
    drawIdleWave();

    try {
      const res = await fetch("/api/scenes");
      const data = await res.json();
      state.scenes = data.scenes || [];
      state.engines = data.engines || [];
      state.minimaxInfo = data.minimax || null;
      if (Array.isArray(data.voice_profiles) && data.voice_profiles.length) {
        state.voiceProfiles = data.voice_profiles;
      }
      state.asrStatus = data.asr || null;
      updateEngineBadge(formatVoicePillLabel());
      renderSceneTabs();
      renderEngineList();
    } catch {
      showToast("Unable to load scenes. Please reload.");
      return;
    }

    // Check URL for incoming Friend PK Challenge (?pkId=... or ?pk=...)
    const loadedPk = await checkIncomingPkFromUrl();
    if (!loadedPk) {
      await loadPassage(state.activeScene, { animate: false });
    }
    await fetchSceneLeaderboard(state.activeScene);
    renderPkArena();
  }

  function renderSceneTabs() {
    const nav = $("sceneNav");
    nav.innerHTML = "";
    state.scenes.forEach((scene) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "scene-tab";
      btn.role = "tab";
      btn.id = `scene-tab-${scene.id}`;
      btn.dataset.scene = scene.id;
      btn.setAttribute("aria-selected", String(scene.id === state.activeScene));
      const iconSvg = (window.Icons.scenes && window.Icons.scenes[scene.id]) || window.Icons.book;
      btn.innerHTML = `<span class="icon">${iconSvg}</span><span>${scene.label}</span>`;
      btn.addEventListener("click", () => selectScene(scene.id));
      nav.appendChild(btn);
    });
  }

  async function selectScene(sceneId) {
    if (sceneId === state.activeScene && state.passage && !state.incomingChallenge) return;
    stopAudioPlayback();
    if (state.isRecording) await stopRecording(false);
    state.activeScene = sceneId;

    document.querySelectorAll(".scene-tab").forEach((tab) => {
      const active = tab.dataset.scene === sceneId;
      tab.setAttribute("aria-selected", String(active));
      if (active) {
        tab.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
      }
    });

    await loadPassage(sceneId, { animate: true });
    await fetchSceneLeaderboard(sceneId);
  }

  async function loadPassage(sceneId, { animate = true, passageId = "" } = {}) {
    stopAudioPlayback();
    resetEvaluationView();

    const box = $("passageBox");
    if (animate) box.classList.add("is-swapping");

    const seen = state.seenByScene[sceneId] || [];
    const params = new URLSearchParams({ scene: sceneId });
    if (passageId) {
      params.set("passage_id", passageId);
    } else if (seen.length) {
      params.set("exclude", seen.join(","));
    }

    try {
      const res = await fetch(`/api/passage?${params.toString()}`);
      const passage = await res.json();
      setActivePassage(passage);
    } catch {
      showToast("Could not load a new story.");
    } finally {
      setTimeout(() => box.classList.remove("is-swapping"), 160);
    }
  }

  function setActivePassage(passage) {
    state.passage = passage;
    const seen = state.seenByScene[passage.scene_id] || [];
    if (!seen.includes(passage.id)) {
      seen.push(passage.id);
      if (seen.length > 10) seen.shift();
      state.seenByScene[passage.scene_id] = seen;
    }

    $("passageLevelBadge").textContent = passage.level || "Level 2–3";
    $("passageGrammarBadge").textContent = passage.grammar || "Power Up";
    $("storyTitle").textContent = passage.title || `${passage.scene_label} Story`;
    $("storyUnit").textContent = passage.unit_ref || "PU L2–3";
    $("keywordTip").hidden = true;
    state.selectedKeyword = null;

    renderSentences(passage, null);
    renderPkArena();
  }

  function cleanMatchToken(rawToken) {
    return String(rawToken || "")
      .toLowerCase()
      .replace(/^[^a-z0-9'-]+|[^a-z0-9'-]+$/g, "");
  }

  function buildVocabLookup(passage) {
    const map = {};
    const vocab = passage && passage.vocab ? passage.vocab : null;
    if (vocab && Object.keys(vocab).length) {
      Object.entries(vocab).forEach(([word, info]) => {
        map[word.toLowerCase()] = {
          word,
          ipa: info.ipa || "",
          en: info.en || "",
          zh: info.zh || "",
          kind: word.includes("-") ? "compound" : "word",
        };
      });
      return map;
    }
    Object.entries((passage && passage.keywords) || {}).forEach(([word, tip]) => {
      const parts = String(tip).split("—");
      map[word.toLowerCase()] = {
        word,
        ipa: parts.length > 1 ? parts[0].trim() : "",
        en: parts.length > 1 ? parts.slice(1).join("—").trim() : String(tip),
        zh: "",
        kind: word.includes("-") ? "compound" : "word",
      };
    });
    return map;
  }

  function findPhraseSpans(rawTokens, phrases) {
    const spans = {};
    const claimed = new Set();
    const normTokens = rawTokens.map(cleanMatchToken);

    (phrases || []).forEach((phraseObj) => {
      const pTokens = String(phraseObj.text || "")
        .trim()
        .split(/\s+/)
        .map(cleanMatchToken)
        .filter(Boolean);
      if (!pTokens.length || pTokens.length > normTokens.length) return;

      for (let i = 0; i <= normTokens.length - pTokens.length; i++) {
        let overlap = false;
        for (let j = 0; j < pTokens.length; j++) {
          if (claimed.has(i + j) || normTokens[i + j] !== pTokens[j]) {
            overlap = true;
            break;
          }
        }
        if (!overlap) {
          spans[i] = { length: pTokens.length, phrase: phraseObj };
          for (let j = 0; j < pTokens.length; j++) {
            claimed.add(i + j);
          }
        }
      }
    });
    return spans;
  }

  function createGrammarCard(note, triggerBtn) {
    const card = document.createElement("div");
    card.className = "grammar-card";
    card.hidden = true;

    const head = document.createElement("div");
    head.className = "grammar-card-head";
    head.innerHTML = `
      <div class="grammar-card-title">
        <span class="grammar-pill-tag">Grammar</span>
        <strong class="grammar-point">${escapeHtml(note.point)}</strong>
        ${note.point_zh ? `<span class="grammar-point-zh">${escapeHtml(note.point_zh)}</span>` : ""}
      </div>
    `;

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "grammar-close-btn";
    closeBtn.setAttribute("aria-label", "Close grammar note");
    closeBtn.innerHTML = `<span class="icon">${window.Icons.close}</span>`;
    closeBtn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      card.hidden = true;
      triggerBtn.classList.remove("is-open");
      triggerBtn.setAttribute("aria-expanded", "false");
    });
    head.appendChild(closeBtn);
    card.appendChild(head);

    const explainEn = document.createElement("p");
    explainEn.className = "grammar-explain-en";
    explainEn.textContent = note.explain_en || "";
    card.appendChild(explainEn);

    if (note.explain_zh) {
      const explainZh = document.createElement("p");
      explainZh.className = "grammar-explain-zh";
      explainZh.textContent = note.explain_zh;
      card.appendChild(explainZh);
    }

    if (note.example) {
      const exBox = document.createElement("div");
      exBox.className = "grammar-example-box";

      const exBody = document.createElement("div");
      exBody.className = "grammar-example-text";
      exBody.innerHTML = `
        <span class="grammar-example-label">Example</span>
        <div class="grammar-example-en">${escapeHtml(note.example)}</div>
        ${note.example_zh ? `<div class="grammar-example-zh">${escapeHtml(note.example_zh)}</div>` : ""}
      `;

      const hearBtn = document.createElement("button");
      hearBtn.type = "button";
      hearBtn.className = "grammar-example-play";
      hearBtn.innerHTML = `<span class="icon">${window.Icons.speaker}</span><span>Hear</span>`;
      hearBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        speakSingleText(note.example, Math.min(state.speed, 0.95));
      });

      exBox.appendChild(exBody);
      exBox.appendChild(hearBtn);
      card.appendChild(exBox);
    }

    return card;
  }

  function getActiveSentences(passage = state.passage) {
    const all = (passage && passage.sentences) || [];
    const limit = state.difficultyMode === "hard" ? 3 : 2;
    return all.slice(0, Math.min(limit, all.length));
  }

  function getActiveFullText(passage = state.passage) {
    return getActiveSentences(passage).join(" ");
  }

  function getRefDurationCacheKey(passage = state.passage) {
    if (!passage) return "";
    return `${passage.id}|${state.difficultyMode}|${state.speed}`;
  }

  function estimateReferenceDuration(passage = state.passage) {
    const key = getRefDurationCacheKey(passage);
    const cached = key ? state.refAudioDurationByKey[key] : 0;
    if (cached && cached >= 1.5) return cached;
    const words = getActiveFullText(passage).trim().split(/\s+/).filter(Boolean).length;
    const speedFactor = Math.max(0.6, Number(state.speed) || 1.0);
    return Math.max(2.5, (words * 0.42) / speedFactor);
  }

  function syncDifficultyModeButton() {
    const btn = $("difficultyModeBtn");
    const txt = $("difficultyModeText");
    if (!btn || !txt) return;
    const isHard = state.difficultyMode === "hard";
    btn.classList.toggle("is-hard", isHard);
    btn.setAttribute("aria-pressed", String(isHard));
    txt.textContent = isHard ? "Normal Mode" : "Hard Mode";
  }

  function renderSentences(passage, wordFeedback) {
    const container = $("sentencesList");
    container.innerHTML = "";
    const sentences = getActiveSentences(passage);
    const vocabMap = buildVocabLookup(passage);
    const phrases = (passage && passage.phrases) || [];
    const grammarByIdx = {};
    ((passage && passage.grammar_notes) || []).forEach((note) => {
      grammarByIdx[note.sentence_index] = note;
    });

    let globalWordIdx = 0;

    sentences.forEach((sentence, sIdx) => {
      const block = document.createElement("div");
      block.className = "sentence-block";

      const p = document.createElement("p");
      p.className = "sentence-line";
      p.dataset.sentenceIndex = String(sIdx);
      p.title = "Tap to hear this sentence in UK English";

      const rawTokens = sentence.trim().split(/\s+/);
      const phraseSpans = wordFeedback ? {} : findPhraseSpans(rawTokens, phrases);

      for (let wIdx = 0; wIdx < rawTokens.length; wIdx++) {
        if (!wordFeedback && phraseSpans[wIdx]) {
          const { length, phrase } = phraseSpans[wIdx];
          const group = document.createElement("span");
          group.className = "phrase-token is-phrase";
          group.title = "Tap to see phrase meaning";
          for (let j = 0; j < length; j++) {
            const tokenSpan = document.createElement("span");
            tokenSpan.className = "word-token";
            tokenSpan.textContent = rawTokens[wIdx + j];
            group.appendChild(tokenSpan);
            if (j < length - 1) {
              group.appendChild(document.createTextNode(" "));
            }
            globalWordIdx += 1;
          }
          group.addEventListener("click", (ev) => {
            ev.stopPropagation();
            showKeywordTip({
              word: phrase.text,
              ipa: "",
              en: phrase.en || "",
              zh: phrase.zh || "",
              kind: phrase.type === "compound" ? "compound" : "phrase",
            });
          });
          p.appendChild(group);
          wIdx += length - 1;
          if (wIdx < rawTokens.length - 1) {
            p.appendChild(document.createTextNode(" "));
          }
          continue;
        }

        const rawToken = rawTokens[wIdx];
        const clean = cleanMatchToken(rawToken);
        const span = document.createElement("span");
        span.className = "word-token";
        span.textContent = rawToken;

        if (wordFeedback && wordFeedback[globalWordIdx]) {
          span.classList.add(`status-${wordFeedback[globalWordIdx].status}`);
        } else if (vocabMap[clean]) {
          span.classList.add("is-keyword");
          span.dataset.keyword = clean;
          span.title = "Tap to see word meaning";
          span.addEventListener("click", (ev) => {
            ev.stopPropagation();
            showKeywordTip(vocabMap[clean]);
          });
        }

        p.appendChild(span);
        if (wIdx < rawTokens.length - 1) {
          p.appendChild(document.createTextNode(" "));
        }
        globalWordIdx += 1;
      }

      const grammarNote = grammarByIdx[sIdx];
      let grammarCard = null;
      if (grammarNote) {
        const gBtn = document.createElement("button");
        gBtn.type = "button";
        gBtn.className = "grammar-btn";
        gBtn.setAttribute("aria-expanded", "false");
        gBtn.title = "View grammar explanation and example";
        gBtn.innerHTML = `<span class="icon">${window.Icons.book}</span><span>Grammar</span>`;

        grammarCard = createGrammarCard(grammarNote, gBtn);
        gBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const willOpen = grammarCard.hidden;
          grammarCard.hidden = !willOpen;
          gBtn.classList.toggle("is-open", willOpen);
          gBtn.setAttribute("aria-expanded", String(willOpen));
        });

        p.appendChild(document.createTextNode(" "));
        p.appendChild(gBtn);
      }

      p.addEventListener("click", () => {
        playSentences([sentence], sIdx);
      });

      block.appendChild(p);
      if (grammarCard) {
        block.appendChild(grammarCard);
      }
      container.appendChild(block);
    });
  }

  function showKeywordTip(entry) {
    state.selectedKeyword = entry.word;
    const kindLabel = entry.kind === "phrase" ? "Phrase" : entry.kind === "compound" ? "Compound" : "Word";
    const kindClass = entry.kind === "phrase" ? "is-phrase" : entry.kind === "compound" ? "is-compound" : "is-word";
    const ipaHtml = entry.ipa ? `<span class="vocab-ipa">${escapeHtml(entry.ipa)}</span>` : "";
    const zhHtml = entry.zh ? `<span class="vocab-zh">${escapeHtml(entry.zh)}</span>` : "";
    const enText = entry.en || entry.tip || "";
    $("keywordTipText").innerHTML = `
      <div class="vocab-tip-head">
        <span class="vocab-kind-pill ${kindClass}">${kindLabel}</span>
        <strong>${escapeHtml(entry.word)}</strong>
        ${ipaHtml}
        ${zhHtml}
      </div>
      ${enText ? `<div class="vocab-tip-en">${escapeHtml(enText)}</div>` : ""}
    `;
    $("keywordTip").hidden = false;
    speakSingleText(entry.word, Math.min(state.speed, 0.95));
  }

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[c]));
  }

  // ---------- Chinese Free British-English TTS & 3-State Playback Engine ----------

  function syncAllPlaybackButtons() {
    const I = window.Icons;
    const { activeId, status } = state.playbackCtrl;

    const applyBtn = (btnId, iconId, textId, kind, idleLabel, idleIcon, playingLabel) => {
      const btn = $(btnId);
      const iconEl = $(iconId);
      const textEl = $(textId);
      if (!btn || !iconEl || !textEl) return;
      const isActive = activeId === kind;
      const isPlaying = isActive && status === "playing";
      const isPaused = isActive && status === "paused";
      btn.classList.toggle("is-playing", isPlaying);
      btn.classList.toggle("is-paused", isPaused);
      if (isPlaying) {
        iconEl.innerHTML = I.pauseBars;
        textEl.textContent = playingLabel || "Pause";
      } else if (isPaused) {
        iconEl.innerHTML = I.refresh;
        textEl.textContent = "Replay";
      } else {
        iconEl.innerHTML = idleIcon;
        textEl.textContent = idleLabel;
      }
    };

    applyBtn("listenBtn", "listenBtnIcon", "listenBtnText", "listen", "Listen (UK)", I.speaker, "Pause");
    applyBtn("comparePlayUkBtn", "compareUkIcon", "compareUkText", "original", "Original", I.speaker, "Pause");
    applyBtn("comparePlayMineBtn", "compareMineIcon", "compareMineText", "mine", "My Recording", I.playTriangle, "Pause");
    applyBtn("comparePlayBothBtn", "compareBothIcon", "compareBothText", "compare", "Compare", I.wave, "Pause");
  }

  function setListenButtonPlaying(playing) {
    state.isPlaying = playing;
    if (!playing && state.playbackCtrl.status === "playing") {
      state.playbackCtrl = { activeId: null, status: "idle" };
    }
    syncAllPlaybackButtons();
  }

  function highlightSentence(index) {
    document.querySelectorAll(".sentence-line").forEach((el) => {
      el.classList.toggle("is-speaking", Number(el.dataset.sentenceIndex) === index);
    });
  }

  function _haltMediaElements() {
    if (state.activeAudioEl) {
      try {
        state.activeAudioEl.pause();
        state.activeAudioEl.currentTime = 0;
      } catch {}
      state.activeAudioEl = null;
    }
    if (state.recordedAudioEl) {
      try {
        state.recordedAudioEl.pause();
        state.recordedAudioEl.currentTime = 0;
      } catch {}
      state.recordedAudioEl = null;
    }
    if ("speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {}
    }
    highlightSentence(-1);
  }

  function pauseActivePlayback(kind) {
    state.playSessionId += 1;
    _haltMediaElements();
    state.isPlaying = false;
    state.playbackCtrl = { activeId: kind, status: "paused" };
    syncAllPlaybackButtons();
  }

  function stopAudioPlayback() {
    state.playSessionId += 1;
    _haltMediaElements();
    state.isPlaying = false;
    state.playbackCtrl = { activeId: null, status: "idle" };
    syncAllPlaybackButtons();
  }

  async function _playSentenceSequence(sentences, startIndexOffset, session, recordRefDuration = false) {
    const t0 = performance.now();
    for (let i = 0; i < sentences.length; i++) {
      if (state.playSessionId !== session) return false;
      highlightSentence(startIndexOffset + i);
      await speakSingleText(sentences[i], state.speed, session);
      if (state.playSessionId !== session) return false;
      if (i < sentences.length - 1) {
        await sleep(360);
      }
    }
    if (recordRefDuration && state.playSessionId === session && state.passage) {
      const elapsedSec = (performance.now() - t0) / 1000;
      if (elapsedSec >= 1.5) {
        state.refAudioDurationByKey[getRefDurationCacheKey(state.passage)] = elapsedSec;
      }
    }
    highlightSentence(-1);
    return state.playSessionId === session;
  }

  async function playSentences(sentences, startIndexOffset = 0, controlKind = "listen") {
    if (!sentences || !sentences.length) return;
    stopAudioPlayback();
    const session = ++state.playSessionId;
    state.isPlaying = true;
    state.playbackCtrl = { activeId: controlKind, status: "playing" };
    syncAllPlaybackButtons();

    const isFullPassage = state.passage && sentences.length === getActiveSentences().length && startIndexOffset === 0;
    await _playSentenceSequence(sentences, startIndexOffset, session, isFullPassage);

    if (state.playSessionId === session) {
      state.isPlaying = false;
      state.playbackCtrl = { activeId: null, status: "idle" };
      syncAllPlaybackButtons();
    }
  }

  async function handlePlaybackButton(kind) {
    // 2nd click while playing -> Pause (button switches to "Replay")
    if (state.playbackCtrl.activeId === kind && state.playbackCtrl.status === "playing") {
      pauseActivePlayback(kind);
      return;
    }

    // 1st click (idle) or 3rd click (paused -> Replay from start)
    if (kind === "listen" || kind === "original") {
      if (!state.passage) return;
      await playSentences(getActiveSentences(), 0, kind);
      return;
    }

    if (kind === "mine") {
      const src = state.recordedBlobUrl;
      if (!src) {
        showToast("Please record your reading first.");
        return;
      }
      stopAudioPlayback();
      const session = ++state.playSessionId;
      state.isPlaying = true;
      state.playbackCtrl = { activeId: "mine", status: "playing" };
      syncAllPlaybackButtons();

      await playHtmlAudio(src, 1.0, session);

      if (state.playSessionId === session) {
        state.isPlaying = false;
        state.playbackCtrl = { activeId: null, status: "idle" };
        syncAllPlaybackButtons();
      }
      return;
    }

    if (kind === "compare") {
      const src = state.recordedBlobUrl;
      if (!state.passage || !src) {
        showToast("Record your reading first to compare with the original.");
        return;
      }
      stopAudioPlayback();
      const session = ++state.playSessionId;
      state.isPlaying = true;
      state.playbackCtrl = { activeId: "compare", status: "playing" };
      syncAllPlaybackButtons();

      // Part 1: Original UK English audio
      showToast("Playing Original UK audio...");
      const ok = await _playSentenceSequence(getActiveSentences(), 0, session, true);
      if (!ok || state.playSessionId !== session) return;

      await sleep(450);
      if (state.playSessionId !== session) return;

      // Part 2: User's own recording
      showToast("Now playing your recording...");
      await playHtmlAudio(src, 1.0, session);

      if (state.playSessionId === session) {
        state.isPlaying = false;
        state.playbackCtrl = { activeId: null, status: "idle" };
        syncAllPlaybackButtons();
      }
    }
  }

  async function speakSingleText(text, speed = state.speed, session = state.playSessionId) {
    const profile = state.voiceProfile || "eva";
    const params = new URLSearchParams({
      text,
      speed: String(speed),
      engine: "auto",
      voice: profile,
    });
    try {
      const resp = await fetch(`/api/tts?${params.toString()}`);
      if (state.playSessionId !== session) return;

      const contentType = resp.headers.get("content-type") || "";
      if (contentType.startsWith("audio/")) {
        updateEngineBadge(formatVoicePillLabel());
        const nativeSpeed = Number(resp.headers.get("X-TTS-Native-Speed") || speed) || 1.0;
        const rate = Math.max(0.75, Math.min(1.25, Number(speed || 1.0) / nativeSpeed));
        const blob = await resp.blob();
        const url = URL.createObjectURL(blob);
        try {
          await playHtmlAudio(url, rate, session);
        } finally {
          URL.revokeObjectURL(url);
        }
        return;
      }
    } catch {
      // Fall through to natural browser British English voice
    }

    if (state.playSessionId !== session) return;
    await speakWithBritishWebSpeech(text, speed, session);
  }

  function updateEngineBadge(label) {
    state.activeEngineLabel = label;
    $("voiceEngineLabel").textContent = label;
  }

  function playHtmlAudio(src, playbackRate, session) {
    return new Promise((resolve) => {
      if (state.playSessionId !== session) return resolve(false);
      const audio = new Audio(src);
      audio.preservesPitch = true;
      audio.mozPreservesPitch = true;
      audio.webkitPreservesPitch = true;
      audio.playbackRate = playbackRate || 1.0;
      state.activeAudioEl = audio;
      const done = (ok) => {
        if (state.activeAudioEl === audio) state.activeAudioEl = null;
        resolve(ok);
      };
      audio.onended = () => done(true);
      audio.onerror = () => done(false);
      audio.play().catch(() => done(false));
    });
  }

  const NOVELTY_VOICE_RE = /albert|bad news|bahh|bells|boing|bubbles|cellos|eddy|flo|grandma|grandpa|jester|organ|reed|rocko|sandy|shelley|superstar|trinoids|whisper|wobble|zarvox|espeak|fred|ralph|junior|kathy|compact/i;

  function ensureVoicesLoaded() {
    return new Promise((resolve) => {
      if (!("speechSynthesis" in window)) return resolve([]);
      const existing = window.speechSynthesis.getVoices() || [];
      if (existing.length > 0) return resolve(existing);
      let settled = false;
      const finish = () => {
        if (settled) return;
        settled = true;
        resolve(window.speechSynthesis.getVoices() || []);
      };
      window.speechSynthesis.onvoiceschanged = finish;
      setTimeout(finish, 450);
    });
  }

  function scoreUkVoiceForKids(v, profileId) {
    const name = (v.name || "").toLowerCase();
    const lang = (v.lang || "").toLowerCase();
    if (NOVELTY_VOICE_RE.test(name)) return -500;
    let score = 0;
    if (/^en[-_]gb/.test(lang)) score += 90;
    else if (/^en[-_](au|ie|nz)/.test(lang)) score += 45;
    else if (/^en/.test(lang)) score += 15;
    else return -999;

    // Studio Neural / Online / Enhanced voices sound dramatically warmer & more human
    if (/natural|neural|online/.test(name)) score += 80;
    if (/enhanced|premium|siri/.test(name)) score += 65;

    // Profile-aware youthful / teenage British female voice ranking
    if (profileId === "eva" || profileId === "radiant") {
      if (/maisie|libby/.test(name)) score += 140;
      else if (/martha|serena|kate|stephanie|google uk english female/.test(name)) score += 75;
      else if (/sonia|fiona|moira|samantha/.test(name)) score += 55;
      else if (/daniel|arthur|oliver|george|ryan|male/.test(name)) score -= 35;
    } else if (profileId === "playful") {
      if (/libby|maisie/.test(name)) score += 135;
      else if (/serena|kate|martha|google uk english female/.test(name)) score += 75;
      else if (/sonia|siri/.test(name)) score += 60;
      else if (/daniel|arthur|male/.test(name)) score -= 30;
    } else {
      if (/sonia|serena/.test(name)) score += 130;
      else if (/libby|kate|martha|google uk english female/.test(name)) score += 75;
      else if (/maisie|fiona/.test(name)) score += 55;
    }
    return score;
  }

  function pickBestKidBritishVoice(voices) {
    if (!voices || !voices.length) return null;
    if (state.customBrowserVoiceName) {
      const exact = voices.find((v) => v.name === state.customBrowserVoiceName);
      if (exact) return exact;
    }
    const ranked = voices
      .map((v) => ({ v, s: scoreUkVoiceForKids(v, state.voiceProfile || "eva") }))
      .filter((x) => x.s > 0)
      .sort((a, b) => b.s - a.s);
    return ranked.length ? ranked[0].v : null;
  }

  async function speakWithBritishWebSpeech(text, speed, session) {
    const voices = await ensureVoicesLoaded();
    return new Promise((resolve) => {
      if (state.playSessionId !== session) return resolve();
      if (!("speechSynthesis" in window) || !voices.length) {
        updateEngineBadge("UK Voice · Offline Mode");
        return setTimeout(resolve, Math.max(950, (text.split(/\s+/).length * 260) / speed));
      }

      const voice = pickBestKidBritishVoice(voices);
      const profile = state.voiceProfile || "eva";
      const shortName = voice ? voice.name.replace(/Microsoft |Google |Apple |Online \(Natural\) - English \(United Kingdom\)/gi, "").trim() : "UK Voice";
      updateEngineBadge(`${shortName || "UK"} · Teen Pace`);

      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = "en-GB";
      if (voice) utter.voice = voice;
      utter.rate = Math.max(0.65, Math.min(1.05, speed));
      // Natural lively teenage warmth without robotic chipmunk distortion
      const isAlreadyYoung = voice && /maisie|libby/i.test(voice.name);
      utter.pitch = isAlreadyYoung ? 1.02 : (profile === "playful" ? 1.08 : profile === "radiant" ? 1.06 : 1.02);

      let finished = false;
      const done = () => {
        if (finished) return;
        finished = true;
        resolve();
      };
      utter.onend = done;
      utter.onerror = done;
      const maxWait = Math.max(3200, (text.split(/\s+/).length * 780) / speed);
      setTimeout(done, maxWait);
      window.speechSynthesis.speak(utter);
    });
  }

  function sleep(ms) {
    return new Promise((r) => setTimeout(r, ms));
  }

  // ---------- Microphone Recording & Acoustic DSP ----------

  async function toggleRecording() {
    if (state.isRecording) {
      await stopRecording(true);
    } else {
      await startRecording();
    }
  }

  async function startRecording() {
    stopAudioPlayback();
    resetEvaluationView();

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      showMicUnavailable("Microphone not supported here. Try a sample voice check below.");
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });

      state.mediaStream = stream;
      state.recordedChunks = [];
      state.spokenFinal = "";
      state.spokenInterim = "";
      state.spokenConfidences = [];
      state.micPeakEnergy = 0;
      $("micFallbackBar").hidden = true;

      // Setup Web Audio live visualizer
      const AudioContextCtor = window.AudioContext || window.webkitAudioContext;
      state.audioCtx = new AudioContextCtor();
      const source = state.audioCtx.createMediaStreamSource(stream);
      state.analyser = state.audioCtx.createAnalyser();
      state.analyser.fftSize = 256;
      state.analyser.smoothingTimeConstant = 0.78;
      source.connect(state.analyser);

      // Setup MediaRecorder
      const mimeType = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
        ? "audio/webm;codecs=opus"
        : (MediaRecorder.isTypeSupported("audio/mp4") ? "audio/mp4" : "");
      state.mediaRecorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
      state.mediaRecorder.ondataavailable = (ev) => {
        if (ev.data && ev.data.size > 0) state.recordedChunks.push(ev.data);
      };
      state.mediaRecorder.start(150);

      // Setup optional British English Speech Recognition
      startSpeechRecognition();

      state.isRecording = true;
      state.recStartMs = performance.now();
      updateRecordButtonUI(true);
      setStudioStatus("Listening...");
      startTimer();
      animateLiveWave();
    } catch {
      showMicUnavailable("Microphone unavailable. Allow access or try a sample.");
    }
  }

  function setStudioStatus(text) {
    const el = $("studioStatus");
    if (!el) return;
    el.textContent = text || "";
    el.hidden = !text;
  }

  function showMicUnavailable(msg) {
    setStudioStatus(msg);
    $("micFallbackBar").hidden = false;
  }

  function startSpeechRecognition() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      state.recognition = null;
      return;
    }
    try {
      const rec = new SR();
      rec.lang = "en-GB";
      rec.continuous = true;
      rec.interimResults = true;
      rec.maxAlternatives = 1;
      rec.onresult = (event) => {
        let interim = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const res = event.results[i];
          const text = (res[0] && res[0].transcript) || "";
          if (res.isFinal) {
            state.spokenFinal += " " + text;
            if (typeof res[0].confidence === "number" && res[0].confidence > 0) {
              state.spokenConfidences.push(res[0].confidence);
            }
          } else {
            interim += " " + text;
          }
        }
        state.spokenInterim = interim.trim();
      };
      rec.onerror = () => {};
      rec.start();
      state.recognition = rec;
    } catch {
      state.recognition = null;
    }
  }

  async function stopRecording(shouldEvaluate = true) {
    if (!state.isRecording) return;
    state.isRecording = false;
    updateRecordButtonUI(false);
    clearInterval(state.recTimerInterval);
    cancelAnimationFrame(state.waveAnimFrame);
    drawIdleWave();

    const durationSec = Math.max(0.2, (performance.now() - state.recStartMs) / 1000);

    if (state.recognition) {
      try { state.recognition.stop(); } catch {}
    }

    const blob = await new Promise((resolve) => {
      if (!state.mediaRecorder || state.mediaRecorder.state === "inactive") {
        resolve(new Blob(state.recordedChunks));
        return;
      }
      state.mediaRecorder.onstop = () => {
        resolve(new Blob(state.recordedChunks, { type: state.mediaRecorder.mimeType || "audio/webm" }));
      };
      try { state.mediaRecorder.stop(); } catch { resolve(new Blob(state.recordedChunks)); }
    });

    if (state.mediaStream) {
      state.mediaStream.getTracks().forEach((t) => t.stop());
      state.mediaStream = null;
    }

    if (state.recordedBlobUrl) URL.revokeObjectURL(state.recordedBlobUrl);
    state.recordedBlob = blob.size > 0 ? blob : null;
    state.recordedBlobUrl = blob.size > 0 ? URL.createObjectURL(blob) : null;
    $("comparePlayMineBtn").disabled = !state.recordedBlobUrl;
    if ($("comparePlayBothBtn")) $("comparePlayBothBtn").disabled = !state.recordedBlobUrl;

    if (!shouldEvaluate) return;

    setStudioStatus("Scoring...");
    await sleep(160);

    const activeText = state.passage ? getActiveFullText() : "";
    const acoustics = await analyzeAudioBlob(blob, durationSec, activeText);
    acoustics.reference_duration_sec = estimateReferenceDuration();
    const spokenText = `${state.spokenFinal} ${state.spokenInterim}`.trim();
    const avgConf = state.spokenConfidences.length
      ? state.spokenConfidences.reduce((a, b) => a + b, 0) / state.spokenConfidences.length
      : 0;

    await runEvaluation({
      audioBlob: state.recordedBlob,
      spokenText,
      asrAvailable: Boolean(window.SpeechRecognition || window.webkitSpeechRecognition),
      asrConfidence: avgConf,
      acoustics,
    });
  }

  function updateRecordButtonUI(recording) {
    const btn = $("recordBtn");
    btn.classList.toggle("is-recording", recording);
    $("recTimer").classList.toggle("is-live", recording);
    if (recording) {
      $("recordBtnIcon").innerHTML = window.Icons.stopSquare;
      $("recordBtnText").textContent = "Stop & Score";
    } else {
      $("recordBtnIcon").innerHTML = window.Icons.mic;
      $("recordBtnText").textContent = "Tap to Record";
    }
  }

  function startTimer() {
    clearInterval(state.recTimerInterval);
    $("recTimer").textContent = "00:00";
    state.recTimerInterval = setInterval(() => {
      const secs = Math.floor((performance.now() - state.recStartMs) / 1000);
      const mm = String(Math.floor(secs / 60)).padStart(2, "0");
      const ss = String(secs % 60).padStart(2, "0");
      $("recTimer").textContent = `${mm}:${ss}`;
    }, 250);
  }

  function drawIdleWave() {
    const canvas = $("liveWaveCanvas");
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    const bars = 36;
    const gap = 5;
    const barW = (w - gap * (bars - 1)) / bars;
    const mid = h / 2;

    for (let i = 0; i < bars; i++) {
      const env = Math.sin((i / (bars - 1)) * Math.PI);
      const barH = 6 + env * 12;
      const x = i * (barW + gap);
      ctx.fillStyle = "rgba(242, 92, 25, 0.22)";
      roundRect(ctx, x, mid - barH / 2, barW, barH, barW / 2);
      ctx.fill();
    }
  }

  function animateLiveWave() {
    const canvas = $("liveWaveCanvas");
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    const data = new Uint8Array(state.analyser ? state.analyser.frequencyBinCount : 64);

    const draw = () => {
      if (!state.isRecording) return;
      state.waveAnimFrame = requestAnimationFrame(draw);
      if (state.analyser) state.analyser.getByteFrequencyData(data);

      ctx.clearRect(0, 0, w, h);
      const bars = 36;
      const gap = 5;
      const barW = (w - gap * (bars - 1)) / bars;
      const mid = h / 2;

      let frameSum = 0;
      for (let i = 0; i < bars; i++) {
        const binIdx = Math.min(data.length - 1, Math.floor((i / bars) * (data.length * 0.65)));
        const norm = data[binIdx] / 255;
        frameSum += norm;
        const barH = Math.max(6, Math.min(h - 6, 8 + norm * (h - 10)));
        const x = i * (barW + gap);
        const grad = ctx.createLinearGradient(0, mid - barH / 2, 0, mid + barH / 2);
        grad.addColorStop(0, "#FF8A3D");
        grad.addColorStop(1, "#F25C19");
        ctx.fillStyle = grad;
        roundRect(ctx, x, mid - barH / 2, barW, barH, barW / 2);
        ctx.fill();
      }
      state.micPeakEnergy = Math.max(state.micPeakEnergy, frameSum / bars);
    };
    draw();
  }

  // ---------- PCM Pitch & Intonation Extraction ----------

  function buildReferenceUkPitchCurve(text, points = 32) {
    const curve = [];
    const sentences = text.split(/(?<=[.!?])\s+/).filter(Boolean);
    const totalChars = Math.max(1, text.length);
    for (let i = 0; i < points; i++) {
      const t = i / (points - 1);
      // British English cadence: gentle onset rise, rhythmic stressed peaks, clean phrase-final drop (or rise on ?)
      const isQuestion = text.trim().endsWith("?");
      const phraseWave = 0.56 + 0.16 * Math.sin(t * Math.PI * (sentences.length * 1.45) + 0.4);
      const microStress = 0.08 * Math.sin(t * Math.PI * 7.2);
      const endingTilt = isQuestion ? (t > 0.82 ? (t - 0.82) * 1.5 : 0) : (t > 0.80 ? -(t - 0.80) * 1.15 : 0);
      const v = Math.max(0.18, Math.min(0.88, phraseWave + microStress + endingTilt + (totalChars % 7) * 0.005));
      curve.push(v);
    }
    return curve;
  }

  async function analyzeAudioBlob(blob, durationSec, targetText) {
    const refCurve = buildReferenceUkPitchCurve(targetText, 32);
    const fallback = {
      duration_sec: durationSec,
      active_ratio: state.micPeakEnergy > 0.08 ? 0.58 : 0.05,
      avg_rms: state.micPeakEnergy * 0.14,
      clarity: state.micPeakEnergy > 0.08 ? 0.72 : 0.25,
      pitch_range_semitones: state.micPeakEnergy > 0.08 ? 6.2 : 0.5,
      pitch_correlation: 0.72,
      rhythm_match: 0.74,
      voiced_segments: Math.max(1, Math.round(durationSec * 2.2)),
      ref_curve: refCurve,
      user_curve: refCurve.map((v, idx) => Math.max(0.15, Math.min(0.9, v + Math.sin(idx) * 0.08))),
    };

    try {
      const arrayBuf = await blob.arrayBuffer();
      const AudioContextCtor = window.AudioContext || window.webkitAudioContext;
      const ctx = state.audioCtx && state.audioCtx.state !== "closed" ? state.audioCtx : new AudioContextCtor();
      const audioBuf = await ctx.decodeAudioData(arrayBuf.slice(0));
      const samples = audioBuf.getChannelData(0);
      const sr = audioBuf.sampleRate;
      const actualDuration = audioBuf.duration || durationSec;

      const frameSize = Math.floor(sr * 0.032);
      const hop = Math.floor(sr * 0.016);
      let rmsSum = 0;
      let activeFrames = 0;
      let totalFrames = 0;
      let voicedSegments = 0;
      let prevVoiced = false;
      const f0Values = [];
      const clarityValues = [];

      const minLag = Math.floor(sr / 420);
      const maxLag = Math.floor(sr / 85);

      for (let pos = 0; pos + frameSize < samples.length; pos += hop) {
        totalFrames += 1;
        let sq = 0;
        for (let k = 0; k < frameSize; k++) {
          const s = samples[pos + k];
          sq += s * s;
        }
        const rms = Math.sqrt(sq / frameSize);
        rmsSum += rms;
        const isVoiced = rms > 0.014;
        if (isVoiced) {
          activeFrames += 1;
          if (!prevVoiced) voicedSegments += 1;
          const { f0, strength } = estimatePitchAutocorr(samples, pos, frameSize, sr, minLag, maxLag);
          if (f0 > 0) {
            f0Values.push(f0);
            clarityValues.push(strength);
          }
        }
        prevVoiced = isVoiced;
      }

      const avgRms = totalFrames > 0 ? rmsSum / totalFrames : 0;
      const activeRatio = totalFrames > 0 ? activeFrames / totalFrames : 0;
      const clarity = clarityValues.length
        ? clarityValues.reduce((a, b) => a + b, 0) / clarityValues.length
        : (activeRatio > 0.2 ? 0.52 : 0.2);

      let pitchRangeSt = 0;
      let userCurve = new Array(32).fill(0.5);
      if (f0Values.length >= 4) {
        const sorted = [...f0Values].sort((a, b) => a - b);
        const lowF0 = sorted[Math.floor(sorted.length * 0.12)];
        const highF0 = sorted[Math.floor(sorted.length * 0.88)];
        pitchRangeSt = Math.max(0, 12 * Math.log2(Math.max(highF0, lowF0 + 1) / Math.max(lowF0, 60)));

        const minC = sorted[Math.floor(sorted.length * 0.08)];
        const maxC = Math.max(minC + 20, sorted[Math.floor(sorted.length * 0.92)]);
        userCurve = resampleArray(f0Values, 32).map((f) =>
          Math.max(0.14, Math.min(0.90, 0.2 + ((f - minC) / (maxC - minC)) * 0.65))
        );
      }

      const pitchCorr = computeCurveSimilarity(refCurve, userCurve);
      const wordCount = Math.max(1, targetText.split(/\s+/).length);
      const expectedSec = Math.max(3.5, wordCount * 0.42);
      const paceMatch = Math.min(actualDuration, expectedSec) / Math.max(actualDuration, expectedSec, 0.1);
      const rhythmMatch = Math.min(1.0, 0.58 * paceMatch + 0.42 * Math.min(1.0, activeRatio / 0.58));

      return {
        duration_sec: Number(actualDuration.toFixed(2)),
        active_ratio: Number(activeRatio.toFixed(3)),
        avg_rms: Number(avgRms.toFixed(4)),
        clarity: Number(Math.max(0, Math.min(1, clarity)).toFixed(3)),
        pitch_range_semitones: Number(pitchRangeSt.toFixed(2)),
        pitch_correlation: Number(pitchCorr.toFixed(3)),
        rhythm_match: Number(rhythmMatch.toFixed(3)),
        voiced_segments: voicedSegments,
        ref_curve: refCurve,
        user_curve: userCurve,
      };
    } catch {
      return fallback;
    }
  }

  function estimatePitchAutocorr(samples, offset, frameSize, sr, minLag, maxLag) {
    let bestLag = -1;
    let bestCorr = 0;
    let energy0 = 0;
    for (let i = 0; i < frameSize; i++) {
      energy0 += samples[offset + i] * samples[offset + i];
    }
    if (energy0 < 1e-6) return { f0: 0, strength: 0 };

    for (let lag = minLag; lag <= maxLag && lag < frameSize / 2; lag += 2) {
      let dot = 0;
      for (let i = 0; i < frameSize - lag; i++) {
        dot += samples[offset + i] * samples[offset + i + lag];
      }
      const norm = dot / energy0;
      if (norm > bestCorr) {
        bestCorr = norm;
        bestLag = lag;
      }
    }
    if (bestLag <= 0 || bestCorr < 0.25) return { f0: 0, strength: bestCorr };
    return { f0: sr / bestLag, strength: Math.min(1.0, bestCorr) };
  }

  function resampleArray(arr, targetLen) {
    if (!arr.length) return new Array(targetLen).fill(0.5);
    const out = [];
    for (let i = 0; i < targetLen; i++) {
      const idx = (i / (targetLen - 1)) * (arr.length - 1);
      const lo = Math.floor(idx);
      const hi = Math.min(arr.length - 1, Math.ceil(idx));
      const frac = idx - lo;
      out.push(arr[lo] * (1 - frac) + arr[hi] * frac);
    }
    return out;
  }

  function computeCurveSimilarity(a, b) {
    if (!a.length || a.length !== b.length) return 0.7;
    let diffSum = 0;
    for (let i = 0; i < a.length; i++) {
      diffSum += Math.abs(a[i] - b[i]);
    }
    const mad = diffSum / a.length;
    return Math.max(0.28, Math.min(0.98, 1.0 - mad * 1.65));
  }

  // ---------- Evaluation API & Results Rendering ----------

  async function persistCurrentScore({ promptSignIn = false } = {}) {
    const fb = window.PowerUpFirebase;
    if (!fb || !state.lastResult || !state.passage || state.scoreSaved) return false;
    if (!promptSignIn && !fb.getCurrentUser()) return false;
    try {
      const saved = await fb.saveReadingAttempt({
        playerName: state.playerName,
        sceneId: state.passage.scene_id,
        passageId: state.passage.id,
        passageTitle: state.passage.title || "Reading Practice",
        overall: state.lastResult.overall,
        stars: state.lastResult.stars,
        dimensions: state.lastResult.dimensions,
        spokenText: state.lastSpokenText || "",
        durationSec: state.lastDurationSec || 0,
      });
      if (!saved) return false;
      if (state.incomingChallenge && state.incomingChallenge.id) {
        await fb.submitPkEntry(state.incomingChallenge.id, {
          playerName: state.playerName,
          overall: state.lastResult.overall,
          stars: state.lastResult.stars,
          dimensions: state.lastResult.dimensions,
        });
      }
      state.scoreSaved = true;
      updateSaveScoreButton();
      return true;
    } catch {
      return false;
    }
  }

  function updateSaveScoreButton() {
    const btn = $("saveScoreBtn");
    const label = $("saveScoreLabel");
    if (!btn || !label) return;
    if (!state.lastResult) {
      btn.hidden = true;
      return;
    }
    btn.hidden = false;
    if (state.scoreSaved) {
      btn.disabled = true;
      label.textContent = "Saved";
    } else {
      btn.disabled = false;
      label.textContent = state.authUser ? "Save Score" : "Sign In & Save";
    }
  }

  async function runEvaluation({ audioBlob = null, spokenText, asrAvailable, asrConfidence, acoustics }) {
    if (!state.passage) return;
    const activeText = getActiveFullText();
    const enrichedAcoustics = {
      ...(acoustics || {}),
      reference_duration_sec: (acoustics && acoustics.reference_duration_sec) || estimateReferenceDuration(),
    };
    try {
      let res;
      if (audioBlob && audioBlob.size > 0) {
        const fd = new FormData();
        const ext = (audioBlob.type || "").includes("mp4") ? "m4a" : "webm";
        fd.append("audio", audioBlob, `reading.${ext}`);
        fd.append("target_text", activeText);
        fd.append("scene_id", state.passage.scene_id);
        fd.append("passage_id", state.passage.id);
        fd.append("passage_title", state.passage.title || "Reading Practice");
        fd.append("player_name", state.playerName);
        fd.append("spoken_text", spokenText || "");
        fd.append("asr_confidence", String(asrConfidence || 0));
        fd.append("acoustics_json", JSON.stringify(enrichedAcoustics));
        res = await fetch("/api/evaluate-audio", { method: "POST", body: fd });
      } else {
        res = await fetch("/api/evaluate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            passage_id: state.passage.id,
            scene_id: state.passage.scene_id,
            passage_title: state.passage.title || "Reading Practice",
            player_name: state.playerName,
            target_text: activeText,
            spoken_text: spokenText,
            asr_available: asrAvailable,
            asr_confidence: asrConfidence,
            acoustics: enrichedAcoustics,
          }),
        });
      }
      const result = await res.json();
      state.lastResult = result;
      state.lastSpokenText = result.recognized_text || spokenText || "";
      state.lastDurationSec = Number(enrichedAcoustics.duration_sec || 0);
      state.scoreSaved = false;
      state.lastCurves = {
        uk: enrichedAcoustics.ref_curve || buildReferenceUkPitchCurve(activeText, 32),
        user: enrichedAcoustics.user_curve || buildReferenceUkPitchCurve(activeText, 32),
      };
      renderEvaluationResult(result);
      updateSaveScoreButton();
      // If already signed in, persist automatically; otherwise wait for user to tap Save/Share
      if (window.PowerUpFirebase && window.PowerUpFirebase.getCurrentUser()) {
        await persistCurrentScore({ promptSignIn: false });
      }
    } catch {
      showToast("Scoring failed. Please try recording again.");
    }
  }

  async function runSampleEvaluation(kind) {
    if (!state.passage) return;
    const activeText = getActiveFullText();
    const words = activeText.split(/\s+/).filter(Boolean);
    const refCurve = buildReferenceUkPitchCurve(activeText, 32);
    const refDur = estimateReferenceDuration();

    if (kind === "high") {
      // Simulate a crisp 5-star British English reading
      const spokenText = activeText;
      const userCurve = refCurve.map((v, i) => Math.max(0.18, Math.min(0.88, v + Math.sin(i * 0.7) * 0.025)));
      setStudioStatus("");
      await runEvaluation({
        spokenText,
        asrAvailable: true,
        asrConfidence: 0.96,
        acoustics: {
          duration_sec: Math.max(3.5, refDur * 1.05),
          reference_duration_sec: refDur,
          active_ratio: 0.68,
          avg_rms: 0.082,
          clarity: 0.94,
          pitch_range_semitones: 8.2,
          pitch_correlation: 0.95,
          rhythm_match: 0.96,
          voiced_segments: Math.round(words.length * 0.7),
          ref_curve: refCurve,
          user_curve: userCurve,
        },
      });
    } else {
      // Simulate a 1-star reading to demonstrate the Try Again flow
      const partialWords = words.slice(0, Math.max(3, Math.floor(words.length * 0.36))).join(" ");
      const flatCurve = refCurve.map((_, i) => 0.42 + Math.sin(i * 0.3) * 0.04);
      setStudioStatus("");
      await runEvaluation({
        spokenText: partialWords,
        asrAvailable: true,
        asrConfidence: 0.46,
        acoustics: {
          duration_sec: 3.1,
          reference_duration_sec: refDur,
          active_ratio: 0.24,
          avg_rms: 0.026,
          clarity: 0.42,
          pitch_range_semitones: 1.4,
          pitch_correlation: 0.45,
          rhythm_match: 0.40,
          voiced_segments: 5,
          ref_curve: refCurve,
          user_curve: flatCurve,
        },
      });
    }
  }

  function resetEvaluationView() {
    state.lastResult = null;
    state.scoreSaved = false;
    updateSaveScoreButton();
    $("scorePanel").hidden = true;
    $("retryCallout").hidden = true;
    $("recTimer").textContent = "00:00";
    setStudioStatus("");
    if (state.passage) {
      renderSentences(state.passage, null);
    }
    renderPkArena();
  }

  function renderEvaluationResult(result) {
    // Highlight word accuracy right inside the passage card
    renderSentences(state.passage, result.word_feedback);

    const panel = $("scorePanel");
    panel.hidden = false;

    const hero = $("scoreHero");
    hero.classList.toggle("needs-retry", Boolean(result.needs_retry));

    // Render 5 SVG stars with staggered pop animation
    const starRow = $("starRow");
    starRow.innerHTML = "";
    for (let i = 1; i <= 5; i++) {
      const lit = i <= result.stars;
      const span = document.createElement("span");
      span.className = `icon star-item ${lit ? "is-lit" : ""}`;
      if (lit) span.style.animationDelay = `${(i - 1) * 70}ms`;
      span.innerHTML = lit ? window.Icons.starFilled : window.Icons.starOutline;
      starRow.appendChild(span);
    }

    const starLabel = result.stars === 1 ? "1 Star" : `${result.stars} Stars`;
    const praise = result.prompt || "";
    $("scoreBadge").textContent = praise ? `${starLabel} · ${praise}` : starLabel;

    // Show Try Again callout when duration exceeded (>3x) or 1 star
    const retryCallout = $("retryCallout");
    retryCallout.hidden = !result.needs_retry;
    if (result.duration_exceeded) {
      $("retryText").textContent = "Too long (over 3× original). Please record again!";
      showToast("Too long — please record again!");
    } else if (result.needs_retry) {
      $("retryText").textContent = "Listen once more and try again!";
    }

    // 3 Factors: Words, Pronunciation, Duration
    const d = result.dimensions;
    const durationScore = typeof d.duration === "number" ? d.duration : d.intonation;
    updateDimensionBar("dimWordsVal", "dimWordsBar", d.words);
    updateDimensionBar("dimPronVal", "dimPronBar", d.pronunciation);
    updateDimensionBar("dimIntonVal", "dimIntonBar", durationScore);

    drawPitchComparison(state.lastCurves.uk, state.lastCurves.user);
    setStudioStatus("");

    renderPkArena();
  }

  function updateDimensionBar(valId, barId, value) {
    $(valId).textContent = `${value}%`;
    const bar = $(barId);
    bar.style.width = "0%";
    bar.classList.toggle("is-low", value < 60);
    requestAnimationFrame(() => {
      bar.style.width = `${Math.max(4, Math.min(100, value))}%`;
    });
  }

  function drawPitchComparison(ukCurve, userCurve) {
    const canvas = $("pitchCompareCanvas");
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    // Subtle baseline grid lines
    ctx.strokeStyle = "rgba(214, 122, 62, 0.12)";
    ctx.lineWidth = 1;
    [0.25, 0.5, 0.75].forEach((ratio) => {
      const y = h * ratio;
      ctx.beginPath();
      ctx.moveTo(8, y);
      ctx.lineTo(w - 8, y);
      ctx.stroke();
    });

    const drawSmooth = (curve, color, dashed, lineWidth) => {
      if (!curve || curve.length < 2) return;
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = lineWidth;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      if (dashed) ctx.setLineDash([6, 5]);
      ctx.beginPath();
      const padX = 12;
      const spanW = w - padX * 2;
      for (let i = 0; i < curve.length; i++) {
        const x = padX + (i / (curve.length - 1)) * spanW;
        const y = h - 10 - curve[i] * (h - 20);
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          const prevX = padX + ((i - 1) / (curve.length - 1)) * spanW;
          const prevY = h - 10 - curve[i - 1] * (h - 20);
          const cx = (prevX + x) / 2;
          ctx.quadraticCurveTo(prevX, prevY, cx, (prevY + y) / 2);
        }
      }
      ctx.stroke();
      ctx.restore();
    };

    drawSmooth(ukCurve, "#CFA078", true, 2.5);
    drawSmooth(userCurve, "#F25C19", false, 3.0);
  }

  // ---------- Friend PK Arena, Peer Audio & Live Leaderboard ----------

  function playPeerRecording(url, label = "Friend voice") {
    if (!url) return;
    stopAudioPlayback();
    if (state.peerAudioEl) {
      try { state.peerAudioEl.pause(); } catch {}
      state.peerAudioEl = null;
    }
    const audio = new Audio(url);
    state.peerAudioEl = audio;
    audio.onended = () => { if (state.peerAudioEl === audio) state.peerAudioEl = null; };
    audio.play().catch(() => showToast(`Unable to play ${label}.`));
  }

  async function fetchSceneLeaderboard(sceneId) {
    const targetScene = sceneId || state.activeScene;
    const all = (window.PowerUpFirebase && window.PowerUpFirebase.getLatestAttempts()) || state.allPublicAttempts || [];
    state.sceneLeaderboard = all.filter((e) => e.scene_id === targetScene);
    renderLeaderboard();
  }

  function renderLeaderboard() {
    const wrap = $("leaderboardWrap");
    const list = $("leaderboardList");
    const sceneObj = state.scenes.find((s) => s.id === state.activeScene);
    const sceneName = sceneObj ? sceneObj.label : "Scene";

    let rows = [];
    if (state.incomingChallenge && state.incomingChallenge.id) {
      $("leaderboardTitle").textContent = "PK Room Standings";
      $("leaderboardSub").textContent = state.incomingChallenge.passage_title || sceneName;
      rows = [
        {
          player_name: `${state.incomingChallenge.player_name} (Host)`,
          overall: state.incomingChallenge.overall,
          stars: state.incomingChallenge.stars,
          recording_url: state.incomingChallenge.recording_url || null,
          subtitle: "Challenge Creator",
        },
        ...(state.incomingChallenge.attempts || []).map((a) => ({
          player_name: a.player_name,
          overall: a.overall,
          stars: a.stars,
          recording_url: a.recording_url || null,
          subtitle: "Challenger",
        })),
      ].sort((a, b) => b.overall - a.overall);
    } else {
      $("leaderboardTitle").textContent = `Top Readers · ${sceneName}`;
      $("leaderboardSub").textContent = state.sceneLeaderboard.length ? `${state.sceneLeaderboard.length} recorded` : "Live scores";
      rows = state.sceneLeaderboard.map((e) => ({
        player_name: e.player_name,
        overall: e.overall,
        stars: e.stars,
        recording_url: e.recording_url || null,
        subtitle: e.passage_title || sceneName,
      }));
    }

    if (!rows.length) {
      wrap.hidden = true;
      return;
    }

    wrap.hidden = false;
    list.innerHTML = "";
    rows.slice(0, 5).forEach((item, idx) => {
      const row = document.createElement("div");
      row.className = `lb-row ${idx === 0 ? "is-top" : ""}`;

      const left = document.createElement("div");
      left.className = "lb-left";
      left.innerHTML = `
        <span class="lb-rank tabular">${idx + 1}</span>
        <div class="lb-info">
          <span class="lb-name">${escapeHtml(item.player_name)}</span>
          <span class="lb-meta">${escapeHtml(item.subtitle)}</span>
        </div>
      `;

      const right = document.createElement("div");
      right.className = "lb-right";

      const starsWrap = document.createElement("div");
      starsWrap.className = "pk-mini-stars";
      renderMiniStars(starsWrap, item.stars);
      right.appendChild(starsWrap);

      const scoreEl = document.createElement("span");
      scoreEl.className = "lb-score tabular";
      scoreEl.textContent = `${item.overall}%`;
      right.appendChild(scoreEl);

      if (item.recording_url) {
        const playBtn = document.createElement("button");
        playBtn.type = "button";
        playBtn.className = "lb-play-btn";
        playBtn.setAttribute("aria-label", `Play ${item.player_name}'s voice`);
        playBtn.innerHTML = `<span class="icon">${window.Icons.playTriangle}</span>`;
        playBtn.addEventListener("click", () => playPeerRecording(item.recording_url, item.player_name));
        right.appendChild(playBtn);
      }

      row.appendChild(left);
      row.appendChild(right);
      list.appendChild(row);
    });
  }

  function getActiveRival() {
    if (state.incomingChallenge) {
      return {
        id: "friend-link",
        name: state.incomingChallenge.player_name || "Friend",
        city: "Friend Invite",
        score: state.incomingChallenge.overall,
        stars: state.incomingChallenge.stars,
        dims: state.incomingChallenge.dimensions,
        recording_url: state.incomingChallenge.recording_url || null,
        isFriend: true,
      };
    }
    return PEER_RIVALS.find((r) => r.id === state.selectedRivalId) || PEER_RIVALS[0];
  }

  function renderPkArena() {
    const rivalsRow = $("pkRivalsRow");
    rivalsRow.innerHTML = "";

    const rivals = state.incomingChallenge
      ? [getActiveRival(), ...PEER_RIVALS]
      : PEER_RIVALS;

    rivals.forEach((rival) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "rival-chip";
      const isSelected = state.incomingChallenge
        ? rival.isFriend
        : rival.id === state.selectedRivalId;
      chip.setAttribute("aria-pressed", String(isSelected));
      chip.textContent = `${rival.name} · ${rival.score}%`;
      chip.addEventListener("click", () => {
        if (state.incomingChallenge && !rival.isFriend) {
          state.incomingChallenge = null;
          $("pkIncomingBanner").hidden = true;
        }
        state.selectedRivalId = rival.id;
        renderPkArena();
      });
      rivalsRow.appendChild(chip);
    });

    const rival = getActiveRival();
    const myRes = state.lastResult;

    $("pkYouAvatar").textContent = (state.playerName || "D").trim().charAt(0).toUpperCase();
    $("pkYouName").textContent = `${state.playerName} (You)`;
    $("pkYouScore").textContent = myRes ? `${myRes.overall}%` : "--";
    $("pkYouScore").classList.toggle("is-leading", Boolean(myRes && myRes.overall >= rival.score));
    renderMiniStars($("pkYouStars"), myRes ? myRes.stars : 0);

    $("pkRivalAvatar").textContent = rival.name.charAt(0).toUpperCase();
    $("pkRivalName").textContent = rival.isFriend ? `${rival.name} (Friend)` : rival.name;
    $("pkRivalScore").textContent = `${rival.score}%`;
    $("pkRivalScore").classList.toggle("is-leading", Boolean(myRes && rival.score > myRes.overall));
    renderMiniStars($("pkRivalStars"), rival.stars);

    const rivalPlayBtn = $("pkRivalPlayBtn");
    rivalPlayBtn.hidden = !rival.recording_url;

    const verdictEl = $("pkVerdict");
    const statusPill = $("pkStatusPill");
    const shareBtn = $("sharePkBtn");
    const previewBtn = $("previewPkBtn");

    if (!myRes) {
      statusPill.textContent = "Record First";
      verdictEl.classList.remove("is-win");
      verdictEl.textContent = `Finish one recording to challenge ${rival.name} and share your PK card!`;
      shareBtn.disabled = true;
      previewBtn.disabled = true;
    } else {
      shareBtn.disabled = false;
      previewBtn.disabled = false;
      const diff = myRes.overall - rival.score;
      if (diff > 0) {
        statusPill.textContent = "You Won!";
        verdictEl.classList.add("is-win");
        verdictEl.textContent = `You beat ${rival.name} by +${diff}%! Share your PK challenge now.`;
      } else if (diff === 0) {
        statusPill.textContent = "Draw";
        verdictEl.classList.add("is-win");
        verdictEl.textContent = `Neck and neck with ${rival.name} at ${myRes.overall}%! Share for a rematch.`;
      } else {
        statusPill.textContent = `${Math.abs(diff)}% to Win`;
        verdictEl.classList.remove("is-win");
        verdictEl.textContent = `${rival.name} leads by ${Math.abs(diff)}%. Try once more or invite a friend!`;
      }
    }

    renderLeaderboard();
  }

  function renderMiniStars(el, count) {
    el.innerHTML = "";
    for (let i = 1; i <= 5; i++) {
      const span = document.createElement("span");
      span.className = `icon ${i <= count ? "lit" : ""}`;
      span.innerHTML = i <= count ? window.Icons.starFilled : window.Icons.starOutline;
      el.appendChild(span);
    }
  }

  async function buildShareablePkLink() {
    if (!state.passage || !state.lastResult) return "";

    const fb = window.PowerUpFirebase;
    if (fb) {
      try {
        await persistCurrentScore({ promptSignIn: true });
        const created = await fb.createPkChallenge({
          creatorName: state.playerName,
          sceneId: state.passage.scene_id,
          passageId: state.passage.id,
          passageTitle: state.passage.title,
          sentences: getActiveSentences(),
          overall: state.lastResult.overall,
          stars: state.lastResult.stars,
          dimensions: state.lastResult.dimensions,
        });
        if (created && created.id) {
          const shortUrl = new URL(window.location.href);
          shortUrl.searchParams.delete("pk");
          shortUrl.searchParams.set("pkId", created.id);
          state.lastShareUrl = shortUrl.toString();
          return state.lastShareUrl;
        }
      } catch {}
    }

    // Fallback: self-contained base64 payload when sign-in popup was cancelled
    const payload = {
      p: state.playerName,
      s: state.passage.scene_id,
      id: state.passage.id,
      t: state.passage.title,
      sent: getActiveSentences(),
      o: state.lastResult.overall,
      st: state.lastResult.stars,
      d: state.lastResult.dimensions,
    };
    const bytes = new TextEncoder().encode(JSON.stringify(payload));
    let binary = "";
    bytes.forEach((b) => (binary += String.fromCharCode(b)));
    const b64 = btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    const url = new URL(window.location.href);
    url.searchParams.delete("pkId");
    url.searchParams.set("pk", b64);
    state.lastShareUrl = url.toString();
    return state.lastShareUrl;
  }

  function applyIncomingChallengeData(challenge) {
    state.incomingChallenge = challenge;
    state.activeScene = challenge.scene_id || "travel";
    document.querySelectorAll(".scene-tab").forEach((tab) => {
      tab.setAttribute("aria-selected", String(tab.dataset.scene === state.activeScene));
    });

    const sceneObj = state.scenes.find((s) => s.id === state.activeScene) || state.scenes[0];
    setActivePassage({
      id: challenge.passage_id || "shared",
      scene_id: state.activeScene,
      scene_label: sceneObj ? sceneObj.label : "Challenge",
      unit_ref: sceneObj ? sceneObj.unit_ref : "PK Match",
      level: "Level 2–3",
      grammar: "PK Challenge Story",
      title: challenge.passage_title || "Friend Challenge",
      sentences: challenge.sentences,
      full_text: challenge.sentences.join(" "),
      keywords: {},
    });

    $("pkIncomingTitle").textContent = `${challenge.player_name} scored ${challenge.overall}% (${challenge.stars} Stars)!`;
    $("pkIncomingSub").textContent = "Read this exact story aloud and beat their British score.";
    $("pkIncomingBanner").hidden = false;
  }

  async function checkIncomingPkFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const pkId = params.get("pkId");
    if (pkId) {
      const fb = window.PowerUpFirebase;
      if (fb && fb.getCurrentUser()) {
        try {
          const data = await fb.fetchPkChallenge(pkId);
          if (data && Array.isArray(data.sentences) && data.sentences.length) {
            applyIncomingChallengeData(data);
            return true;
          }
        } catch {}
      } else {
        state.pendingPkId = pkId;
        showToast("Sign in with Google to load your friend's PK room!");
      }
    }

    const raw = params.get("pk");
    if (!raw) return false;
    try {
      const padded = raw.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((raw.length + 3) % 4);
      const bin = atob(padded);
      const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
      const data = JSON.parse(new TextDecoder().decode(bytes));
      if (!data || !Array.isArray(data.sent) || !data.sent.length) return false;

      applyIncomingChallengeData({
        id: "",
        player_name: data.p || "Friend",
        scene_id: data.s || "travel",
        passage_id: data.id || "shared",
        passage_title: data.t || "Friend Challenge",
        sentences: data.sent,
        overall: Number(data.o) || 85,
        stars: Number(data.st) || 4,
        dimensions: data.d || { words: 85, pronunciation: 85, intonation: 85 },
        recording_url: null,
        attempts: [],
      });
      return true;
    } catch {
      return false;
    }
  }

  async function openShareSheet() {
    if (!state.lastResult || !state.passage) return;
    const shareUrl = await buildShareablePkLink();
    $("shareLinkInput").value = shareUrl;
    drawPkPosterCanvas();
    $("shareModal").showModal();
  }

  function drawPkPosterCanvas() {
    const canvas = $("pkPosterCanvas");
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    const res = state.lastResult;
    const passage = state.passage;

    const bg = ctx.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, "#FF8A3D");
    bg.addColorStop(0.52, "#F25C19");
    bg.addColorStop(1, "#D6440B");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    const orb1 = ctx.createRadialGradient(w * 0.88, h * 0.14, 10, w * 0.88, h * 0.14, 240);
    orb1.addColorStop(0, "rgba(255, 224, 178, 0.36)");
    orb1.addColorStop(1, "rgba(255, 224, 178, 0)");
    ctx.fillStyle = orb1;
    ctx.fillRect(0, 0, w, h);

    ctx.fillStyle = "#FFFFFF";
    roundRect(ctx, 28, 28, w - 56, h - 56, 28);
    ctx.fill();

    const brandPillText = "POWERUP SPEAK · PK";
    ctx.font = "700 15px -apple-system, BlinkMacSystemFont, sans-serif";
    const brandPillW = Math.ceil(ctx.measureText(brandPillText).width) + 34;
    ctx.fillStyle = "#FFF3E8";
    roundRect(ctx, 56, 54, brandPillW, 34, 17);
    ctx.fill();
    ctx.fillStyle = "#D94B0F";
    ctx.fillText(brandPillText, 73, 76);

    ctx.fillStyle = "#8C8076";
    ctx.font = "600 15px -apple-system, BlinkMacSystemFont, sans-serif";
    ctx.textAlign = "right";
    ctx.fillText(`${passage.scene_label} · ${passage.level}`, w - 58, 76);
    ctx.textAlign = "left";

    ctx.fillStyle = "#1D1916";
    ctx.font = "800 30px -apple-system, BlinkMacSystemFont, sans-serif";
    ctx.fillText(`${state.playerName}'s Challenge`, 56, 134);

    ctx.fillStyle = "#5C534C";
    ctx.font = "600 18px -apple-system, BlinkMacSystemFont, sans-serif";
    ctx.fillText(`Story: ${passage.title}`, 56, 166);

    ctx.fillStyle = "#FFF4EC";
    roundRect(ctx, w - 216, 106, 160, 118, 24);
    ctx.fill();
    ctx.fillStyle = "#E04A0E";
    ctx.font = "800 50px -apple-system, BlinkMacSystemFont, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(`${res.overall}%`, w - 136, 168);
    ctx.fillStyle = "#8C8076";
    ctx.font = "700 13px -apple-system, BlinkMacSystemFont, sans-serif";
    ctx.fillText("BRITISH MATCH", w - 136, 200);
    ctx.textAlign = "left";

    for (let i = 0; i < 5; i++) {
      drawVectorStar(ctx, 74 + i * 38, 204, 14, i < res.stars ? "#FFB020" : "#E7DDD3");
    }

    const dims = [
      { label: "Words", val: res.dimensions.words },
      { label: "Pronunciation", val: res.dimensions.pronunciation },
      { label: "Intonation", val: res.dimensions.intonation },
    ];
    dims.forEach((d, idx) => {
      const colW = 196;
      const x = 56 + idx * (colW + 20);
      const y = 264;
      ctx.fillStyle = "#FFFBF8";
      roundRect(ctx, x, y, colW, 78, 16);
      ctx.fill();
      ctx.strokeStyle = "rgba(214, 122, 62, 0.16)";
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.fillStyle = "#5C534C";
      ctx.font = "600 14px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.fillText(d.label, x + 16, y + 28);

      ctx.fillStyle = "#1D1916";
      ctx.font = "800 20px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.textAlign = "right";
      ctx.fillText(`${d.val}%`, x + colW - 16, y + 30);
      ctx.textAlign = "left";

      ctx.fillStyle = "#F1E5DA";
      roundRect(ctx, x + 16, y + 48, colW - 32, 10, 5);
      ctx.fill();

      ctx.fillStyle = "#F25C19";
      roundRect(ctx, x + 16, y + 48, Math.max(12, ((colW - 32) * d.val) / 100), 10, 5);
      ctx.fill();
    });

    ctx.fillStyle = "#1D1916";
    roundRect(ctx, 56, 366, w - 112, 42, 21);
    ctx.fill();
    ctx.fillStyle = "#FFFFFF";
    ctx.font = "700 15px -apple-system, BlinkMacSystemFont, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("Open the PK link and try to beat my British English score!", w / 2, 392);
    ctx.textAlign = "left";
  }

  function drawVectorStar(ctx, cx, cy, r, fill) {
    ctx.save();
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const rad = i % 2 === 0 ? r : r * 0.46;
      const angle = (Math.PI / 5) * i - Math.PI / 2;
      const x = cx + Math.cos(angle) * rad;
      const y = cy + Math.sin(angle) * rad;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.restore();
  }

  function roundRect(ctx, x, y, width, height, radius) {
    const r = Math.min(radius, width / 2, height / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + width, y, x + width, y + height, r);
    ctx.arcTo(x + width, y + height, x, y + height, r);
    ctx.arcTo(x, y + height, x, y, r);
    ctx.arcTo(x, y, x + width, y, r);
    ctx.closePath();
  }

  // ---------- Modals & UI Event Bindings ----------

  function updatePlayerDisplays() {
    $("playerNameLabel").textContent = state.playerName;
    $("playerNameInput").value = state.playerName;
  }

  function renderEngineList() {
    const list = $("engineList");
    if (!list) return;
    list.innerHTML = "";

    (state.voiceProfiles || []).forEach((prof) => {
      const isSelected = prof.id === state.voiceProfile;
      const row = document.createElement("button");
      row.type = "button";
      row.className = `engine-row ${isSelected ? "is-active" : ""}`;
      row.style.width = "100%";
      row.style.textAlign = "left";
      row.innerHTML = `
        <div>
          <div class="engine-row-title">${escapeHtml(prof.label)}</div>
          <div class="engine-row-meta">${escapeHtml(prof.desc)}</div>
        </div>
        <span class="engine-tag">${isSelected ? "Active" : "Try"}</span>
      `;
      row.addEventListener("click", () => {
        state.voiceProfile = prof.id;
        state.customBrowserVoiceName = "";
        updateEngineBadge(formatVoicePillLabel());
        renderEngineList();
        const session = ++state.playSessionId;
        speakSingleText("Hi there! Let's read our bright English story together.", state.speed, session);
        showToast(`Voice switched to ${prof.label}`);
        if (window.PowerUpFirebase && window.PowerUpFirebase.getCurrentUser()) {
          window.PowerUpFirebase.saveUserProfile({
            displayName: state.playerName,
            voiceProfile: state.voiceProfile,
            speed: state.speed,
          }).catch(() => {});
        }
      });
      list.appendChild(row);
    });
  }

  function bindEvents() {
    const authBtn = $("authBtn");
    if (authBtn) {
      authBtn.addEventListener("click", async () => {
        const fb = window.PowerUpFirebase;
        if (!fb) return;
        try {
          if (state.authUser) {
            await fb.signOut();
            showToast("Signed out.");
          } else {
            await fb.signInWithGoogle();
            showToast("Signed in with Google!");
          }
        } catch {
          showToast("Sign-in cancelled or blocked.");
        }
      });
    }

    const saveScoreBtn = $("saveScoreBtn");
    if (saveScoreBtn) {
      saveScoreBtn.addEventListener("click", async () => {
        const ok = await persistCurrentScore({ promptSignIn: true });
        if (ok) showToast("Score saved to Top Readers!");
        else showToast("Sign in with Google to save your score.");
      });
    }

    $("listenBtn").addEventListener("click", () => {
      handlePlaybackButton("listen");
    });

    const difficultyBtn = $("difficultyModeBtn");
    if (difficultyBtn) {
      difficultyBtn.addEventListener("click", () => {
        stopAudioPlayback();
        state.difficultyMode = state.difficultyMode === "hard" ? "normal" : "hard";
        syncDifficultyModeButton();
        resetEvaluationView();
        showToast(
          state.difficultyMode === "hard"
            ? "Hard Mode: 3 sentences"
            : "Normal Mode: 2 sentences"
        );
      });
    }

    $("keywordTipPlayBtn").addEventListener("click", () => {
      if (state.selectedKeyword) {
        speakSingleText(state.selectedKeyword, Math.min(state.speed, 0.95));
      }
    });

    document.querySelectorAll(".speed-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.speed = Number(btn.dataset.speed) || 1.0;
        syncSpeedButtons();
        updateEngineBadge(formatVoicePillLabel());
        showToast(`UK speed set to ${state.speed}x`);
        if (window.PowerUpFirebase && window.PowerUpFirebase.getCurrentUser()) {
          window.PowerUpFirebase.saveUserProfile({
            displayName: state.playerName,
            voiceProfile: state.voiceProfile,
            speed: state.speed,
          }).catch(() => {});
        }
      });
    });

    $("switchStoryBtn").addEventListener("click", async () => {
      const btn = $("switchStoryBtn");
      btn.classList.add("is-spinning");
      setTimeout(() => btn.classList.remove("is-spinning"), 480);
      if (state.incomingChallenge) {
        state.incomingChallenge = null;
        $("pkIncomingBanner").hidden = true;
      }
      await loadPassage(state.activeScene, { animate: true });
      await fetchSceneLeaderboard(state.activeScene);
      showToast("Fresh Power Up story loaded!");
    });

    $("recordBtn").addEventListener("click", toggleRecording);
    $("retryBtn").addEventListener("click", () => {
      resetEvaluationView();
      toggleRecording();
    });

    $("demoHighBtn").addEventListener("click", () => runSampleEvaluation("high"));
    $("demoRetryBtn").addEventListener("click", () => runSampleEvaluation("low"));

    $("comparePlayUkBtn").addEventListener("click", () => {
      handlePlaybackButton("original");
    });

    $("comparePlayMineBtn").addEventListener("click", () => {
      handlePlaybackButton("mine");
    });

    const compareBothBtn = $("comparePlayBothBtn");
    if (compareBothBtn) {
      compareBothBtn.addEventListener("click", () => {
        handlePlaybackButton("compare");
      });
    }

    $("pkRivalPlayBtn").addEventListener("click", () => {
      const rival = getActiveRival();
      if (rival && rival.recording_url) {
        playPeerRecording(rival.recording_url, rival.name);
      }
    });

    $("sharePkBtn").addEventListener("click", openShareSheet);
    $("previewPkBtn").addEventListener("click", async () => {
      const url = await buildShareablePkLink();
      if (!url) return;
      window.history.replaceState({}, "", url);
      resetEvaluationView();
      await checkIncomingPkFromUrl();
      renderPkArena();
      window.scrollTo({ top: 0, behavior: "smooth" });
      showToast("Previewing Friend PK Mode!");
    });

    $("pkDismissBtn").addEventListener("click", () => {
      state.incomingChallenge = null;
      $("pkIncomingBanner").hidden = true;
      const cleanUrl = new URL(window.location.href);
      cleanUrl.searchParams.delete("pk");
      cleanUrl.searchParams.delete("pkId");
      window.history.replaceState({}, "", cleanUrl.toString());
      renderPkArena();
    });

    $("closeShareModal").addEventListener("click", () => $("shareModal").close());
    $("shareModal").addEventListener("click", (e) => {
      if (e.target === $("shareModal")) $("shareModal").close();
    });

    $("copyLinkBtn").addEventListener("click", async () => {
      const val = $("shareLinkInput").value;
      try {
        await navigator.clipboard.writeText(val);
      } catch {
        $("shareLinkInput").select();
        document.execCommand("copy");
      }
      showToast("PK Challenge link copied!");
    });

    $("downloadPosterBtn").addEventListener("click", () => {
      const link = document.createElement("a");
      link.download = `powerup-pk-${state.activeScene}-${state.lastResult ? state.lastResult.overall : "card"}.png`;
      link.href = $("pkPosterCanvas").toDataURL("image/png");
      link.click();
      showToast("PK Card PNG saved!");
    });

    $("nativeShareBtn").addEventListener("click", async () => {
      const url = $("shareLinkInput").value;
      const text = `I scored ${state.lastResult.overall}% (${state.lastResult.stars} stars) on PowerUp Speak! Can you beat my British English reading?`;
      if (navigator.share) {
        try {
          await navigator.share({ title: "PowerUp Speak PK Challenge", text, url });
          return;
        } catch {}
      }
      try { await navigator.clipboard.writeText(`${text} ${url}`); } catch {}
      showToast("Challenge message copied — paste to any friend!");
    });

    $("profileBtn").addEventListener("click", () => $("profileModal").showModal());
    $("closeProfileModal").addEventListener("click", () => $("profileModal").close());
    $("profileModal").addEventListener("click", (e) => {
      if (e.target === $("profileModal")) $("profileModal").close();
    });
    $("saveProfileBtn").addEventListener("click", async () => {
      const val = $("playerNameInput").value.trim() || "Doremi";
      const nextName = val.slice(0, 18);
      const fb = window.PowerUpFirebase;
      if (fb) {
        try {
          await fb.saveUserProfile({
            displayName: nextName,
            voiceProfile: state.voiceProfile,
            speed: state.speed,
          });
          state.playerName = nextName;
          updatePlayerDisplays();
          renderPkArena();
          $("profileModal").close();
          showToast(`Display name saved as ${state.playerName}`);
          return;
        } catch {
          showToast("Sign in with Google to save your display name.");
          return;
        }
      }
      state.playerName = nextName;
      updatePlayerDisplays();
      renderPkArena();
      $("profileModal").close();
    });

    $("voiceEngineBtn").addEventListener("click", () => $("engineModal").showModal());
    $("closeEngineModal").addEventListener("click", () => $("engineModal").close());
    $("engineModal").addEventListener("click", (e) => {
      if (e.target === $("engineModal")) $("engineModal").close();
    });

    if ("speechSynthesis" in window) {
      window.speechSynthesis.getVoices();
    }
  }

  document.addEventListener("DOMContentLoaded", initApp);
})();
