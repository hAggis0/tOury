import axios from 'axios';

const TOKEN_KEY = 'token';
const USER_KEY = 'user';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

function persistAuth({ access_token, user }) {
  localStorage.setItem(TOKEN_KEY, access_token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

function clearAuthStorage() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

function extractErrorMessage(error) {
  const data = error.response?.data;
  if (typeof data === 'string') return data;
  if (data?.error) return data.error;
  if (data?.detail) {
    return typeof data.detail === 'string' ? data.detail : data.detail[0]?.msg || 'Request failed';
  }
  return error.message || 'Something went wrong. Please try again.';
}

export async function signup(email, password) {
  const { data } = await api.post('/auth/signup', { email, password });
  persistAuth(data);
  return data;
}

export async function login(email, password) {
  const { data } = await api.post('/auth/login', { email, password });
  persistAuth(data);
  return data;
}

export function logout() {
  clearAuthStorage();
}

export async function getMyProfile() {
  const { data } = await api.get('/profiles/me');
  localStorage.setItem(USER_KEY, JSON.stringify(data));
  return data;
}

export async function getPlaces(params = {}) {
  const { data } = await api.get('/places/', {
    params: { limit: 100, ...params },
  });
  return data;
}

export async function getCategories() {
  const { data } = await api.get('/categories/');
  return data;
}

export async function getFavorites() {
  const { data } = await api.get('/favorites/');
  return data;
}

export async function addFavorite(placeId) {
  const { data } = await api.post(`/favorites/${placeId}`);
  return data;
}

export async function removeFavorite(placeId) {
  await api.delete(`/favorites/${placeId}`);
}

export { extractErrorMessage };
export default api;
