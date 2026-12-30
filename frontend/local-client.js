/**
 * PowerUp Speak — China-Native Local Storage & REST Client
 *
 * Zero external Google/Firebase CDN requests.
 * Persists player profile in localStorage and saves scores / leaderboards / Friend PK
 * directly to the Tencent Cloud server's built-in SQLite API.
 */

(() => {
  "use strict";

  const PROFILE_KEY = "powerup_speak_profile_v1";
  const LOCAL_USER = { uid: "local-reader", displayName: "Doremi", isLocal: true };

  let latestPublicAttempts = [];
  let latestPkEntries = [];
  let authListeners = [];
  let attemptsCallbacks = [];
  let pkEntriesCallbacks = [];

  function loadUserProfile() {
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      if (raw) return Promise.resolve(JSON.parse(raw));
    } catch {}
    return Promise.resolve({
      displayName: "Doremi",
      voiceProfile: "eva",
      speed: 1.0,
    });
  }

  function saveUserProfile({ displayName, voiceProfile, speed }) {
    const profile = {
      displayName: String(displayName || "Doremi").trim().slice(0, 24) || "Doremi",
      voiceProfile: voiceProfile || "eva",
      speed: Number(speed) === 0.8 ? 0.8 : 1.0,
    };
    try {
      localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
    } catch {}
    return Promise.resolve(profile);
  }

  async function refreshAttempts() {
    try {
      const res = await fetch("/api/attempts");
      if (!res.ok) return latestPublicAttempts;
      const data = await res.json();
      latestPublicAttempts = Array.isArray(data.attempts) ? data.attempts : [];
      attemptsCallbacks.forEach((cb) => cb(latestPublicAttempts));
    } catch {}
    return latestPublicAttempts;
  }

  async function saveReadingAttempt(payload) {
    const res = await fetch("/api/attempts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload || {}),
    });
    if (!res.ok) return null;
    const saved = await res.json();
    await refreshAttempts();
    return saved;
  }

  async function createPkChallenge(payload) {
    const res = await fetch("/api/pk", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload || {}),
    });
    if (!res.ok) return null;
    return await res.json();
  }

  async function fetchPkChallenge(challengeId) {
    if (!challengeId) return null;
    const res = await fetch(`/api/pk/${encodeURIComponent(challengeId)}`);
    if (!res.ok) return null;
    return await res.json();
  }

  async function watchPkEntries(challengeId) {
    if (!challengeId) {
      latestPkEntries = [];
      pkEntriesCallbacks.forEach((cb) => cb(latestPkEntries));
      return;
    }
    try {
      const res = await fetch(`/api/pk/${encodeURIComponent(challengeId)}/entries`);
      if (!res.ok) return;
      const data = await res.json();
      latestPkEntries = Array.isArray(data.entries) ? data.entries : [];
      pkEntriesCallbacks.forEach((cb) => cb(latestPkEntries));
    } catch {}
  }

  async function submitPkEntry(challengeId, payload) {
    if (!challengeId) return null;
    const res = await fetch(`/api/pk/${encodeURIComponent(challengeId)}/entries`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload || {}),
    });
    if (!res.ok) return null;
    const saved = await res.json();
    await watchPkEntries(challengeId);
    return saved;
  }

  async function initLocalClient() {
    const profile = await loadUserProfile();
    await refreshAttempts();
    authListeners.forEach((cb) => cb(LOCAL_USER, profile));
    return LOCAL_USER;
  }

  window.PowerUpFirebase = {
    init: initLocalClient,
    getCurrentUser: () => LOCAL_USER,
    signInWithGoogle: async () => LOCAL_USER,
    ensureSignedIn: async () => LOCAL_USER,
    signOut: async () => {},
    loadUserProfile,
    saveUserProfile,
    saveReadingAttempt,
    createPkChallenge,
    fetchPkChallenge,
    submitPkEntry,
    watchPkEntries,
    getLatestAttempts: () => latestPublicAttempts,
    getLatestPkEntries: () => latestPkEntries,
    onAuthChange(cb) {
      authListeners.push(cb);
      loadUserProfile().then((profile) => cb(LOCAL_USER, profile)).catch(() => {});
    },
    onAttemptsChange(cb) {
      attemptsCallbacks.push(cb);
      cb(latestPublicAttempts);
    },
    onPkEntriesChange(cb) {
      pkEntriesCallbacks.push(cb);
      cb(latestPkEntries);
    },
  };

  initLocalClient().catch(() => {});
})();
