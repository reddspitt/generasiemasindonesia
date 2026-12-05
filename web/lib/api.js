"use client";

const TOKEN_KEY = "gei_token";

export function getToken() {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  if (typeof window === "undefined") return;
  if (token) window.localStorage.setItem(TOKEN_KEY, token);
  else window.localStorage.removeItem(TOKEN_KEY);
}

export function isLoggedIn() {
  return !!getToken();
}

async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  let url = `/api${path}`;
  if (auth) {
    const token = getToken();
    if (token) {
      // Send the token as a query parameter. The sandbox preview proxy strips
      // Authorization headers and cookies, but preserves the URL query string,
      // so this is the only credential that reliably reaches the backend.
      const sep = url.includes("?") ? "&" : "?";
      url += `${sep}token=${encodeURIComponent(token)}`;
    }
  }
  const res = await fetch(url, {
    method,
    headers,
    credentials: "same-origin",
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  const data = text ? JSON.parse(text) : null;
  if (!res.ok) {
    const detail = data?.detail || data?.message || res.statusText;
    const err = new Error(detail);
    err.status = res.status;
    throw err;
  }
  return data;
}

export const api = {
  // auth
  register: (payload) => request("/auth/register", { method: "POST", body: payload, auth: false }),
  login: (payload) => request("/auth/login", { method: "POST", body: payload, auth: false }),
  me: () => request("/auth/me"),
  logout: () => request("/auth/logout", { method: "POST" }),

  // families & children
  families: () => request("/families"),
  createFamily: (name) => request("/families", { method: "POST", body: { name } }),
  children: (familyId) => request(`/children${familyId ? `?family_id=${familyId}` : ""}`),
  createChild: (payload) => request("/children", { method: "POST", body: payload }),
  updateChild: (id, payload) => request(`/children/${id}`, { method: "PUT", body: payload }),

  // academy
  contents: (ageGroup) => request(`/academy/contents${ageGroup ? `?age_group=${ageGroup}` : ""}`),
  getContent: (id) => request(`/academy/contents/${id}`),
  categories: () => request("/categories"),

  // development journal
  observations: (childId) => request(`/development/observations?child_id=${childId}`),
  addObservation: (childId, payload) =>
    request(`/development/observations?child_id=${childId}`, { method: "POST", body: payload }),

  // consultation
  consult: (payload) => request("/consultations", { method: "POST", body: payload }),

  // consents & privacy
  consents: () => request("/consents"),
  createConsent: (payload) => request("/consents", { method: "POST", body: payload }),
  privacyAction: (action) => request("/privacy/action", { method: "POST", body: { action } }),

  // finance (Family Financial Wellness)
  financeCategories: () => request("/finance/categories"),
  financeTransactions: (familyId, month) =>
    request(`/finance/transactions?family_id=${familyId}${month ? `&month=${month}` : ""}`),
  addTransaction: (payload) => request("/finance/transactions", { method: "POST", body: payload }),
  financeSummary: (familyId, month) =>
    request(`/finance/summary?family_id=${familyId}${month ? `&month=${month}` : ""}`),
  financeBudgets: (familyId, month) =>
    request(`/finance/budgets?family_id=${familyId}${month ? `&month=${month}` : ""}`),
  addBudget: (payload) => request("/finance/budgets", { method: "POST", body: payload }),
  savingsGoals: (familyId) => request(`/finance/savings-goals?family_id=${familyId}`),
  addSavingsGoal: (payload) => request("/finance/savings-goals", { method: "POST", body: payload }),
  updateSavingsGoal: (id, payload) => request(`/finance/savings-goals/${id}`, { method: "PUT", body: payload }),
  recurringPayments: (familyId) => request(`/finance/recurring-payments?family_id=${familyId}`),
  addRecurring: (payload) => request("/finance/recurring-payments", { method: "POST", body: payload }),
  financeCalculator: (payload) => request("/finance/calculator", { method: "POST", body: payload }),
  financeConsult: (payload) => request("/finance/consult", { method: "POST", body: payload }),

  // Dreamland Stories (Section 5.12)
  storyCategories: () => request("/stories/categories"),
  stories: (ageGroup, categoryId) => {
    const params = new URLSearchParams();
    if (ageGroup) params.set("age_group", ageGroup);
    if (categoryId) params.set("category_id", categoryId);
    const qs = params.toString();
    return request(`/stories${qs ? `?${qs}` : ""}`);
  },
  getStory: (id) => request(`/stories/${id}`),
  generateStory: (payload) => request("/stories/generate", { method: "POST", body: payload }),
  reviewStory: (id, payload) => request(`/stories/${id}/review`, { method: "POST", body: payload }),

  // Little Genius Games (Section 5.11)
  gamePathways: () => request("/games/pathways"),
  games: (ageGroup, pathway) => {
    const params = new URLSearchParams();
    if (ageGroup) params.set("age_group", ageGroup);
    if (pathway) params.set("pathway", pathway);
    const qs = params.toString();
    return request(`/games${qs ? `?${qs}` : ""}`);
  },
  getGame: (id) => request(`/games/${id}`),
  playGame: (id, payload) => request(`/games/${id}/play`, { method: "POST", body: payload }),
  gameSessions: (childId) => request(`/games/sessions/${childId}`),
  gameActivity: (id) => request(`/games/${id}/activity`),
};
