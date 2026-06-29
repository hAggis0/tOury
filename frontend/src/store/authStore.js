import { create } from 'zustand';
import {
  signup as apiSignup,
  login as apiLogin,
  logout as apiLogout,
  getMyProfile,
  getStoredToken,
  getStoredUser,
  extractErrorMessage,
} from '../services/api';

export const useAuthStore = create((set, get) => ({
  user: getStoredUser(),
  isAuthenticated: Boolean(getStoredToken()),
  isInitializing: true,
  modalOpen: false,
  modalTab: 'login',
  modalMessage: 'Sign in to access this feature',

  initializeAuth: async () => {
    const token = getStoredToken();
    if (!token) {
      set({ isInitializing: false, user: null, isAuthenticated: false });
      return;
    }

    try {
      const profile = await getMyProfile();
      set({
        user: profile,
        isAuthenticated: true,
        isInitializing: false,
      });
    } catch {
      apiLogout();
      set({
        user: null,
        isAuthenticated: false,
        isInitializing: false,
      });
    }
  },

  openLoginModal: (tab = 'login', message = 'Sign in to access this feature') =>
    set({ modalOpen: true, modalTab: tab, modalMessage: message }),

  closeLoginModal: () =>
    set({ modalOpen: false, modalMessage: 'Sign in to access this feature' }),

  setModalTab: (tab) => set({ modalTab: tab }),

  login: async (email, password) => {
    try {
      const data = await apiLogin(email, password);
      set({
        user: data.user,
        isAuthenticated: true,
        modalOpen: false,
      });
      return data.user;
    } catch (error) {
      throw new Error(extractErrorMessage(error));
    }
  },

  signup: async (email, password) => {
    try {
      const data = await apiSignup(email, password);
      set({
        user: data.user,
        isAuthenticated: true,
        modalOpen: false,
      });
      return data.user;
    } catch (error) {
      throw new Error(extractErrorMessage(error));
    }
  },

  logout: () => {
    apiLogout();
    set({ user: null, isAuthenticated: false });
  },

  requireAuth: (callback) => {
    if (get().isAuthenticated) {
      callback?.();
      return true;
    }
    get().openLoginModal('login');
    return false;
  },

  setUser: (user) => set({ user }),
}));
