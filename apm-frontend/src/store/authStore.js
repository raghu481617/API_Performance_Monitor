import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      isAuthenticated: false,
      isHydrated: false, // Store rehydration
      isSessionChecked: false, // Initial backend session check

      setAuth: (data) => set({
        user: data.user,
        accessToken: data.access_token,
        isAuthenticated: true,
        isSessionChecked: true,
      }),

      updateAccessToken: (token) => set({ accessToken: token }),

      logout: () => {
        set({
          user: null,
          accessToken: null,
          isAuthenticated: false,
          isSessionChecked: true,
        });
        localStorage.removeItem('apm-auth-storage');
      },

      setHydrated: () => set({ isHydrated: true }),
      setSessionChecked: (val) => set({ isSessionChecked: val }),
    }),
    {
      name: 'apm-auth-storage',
      storage: createJSONStorage(() => localStorage),
      onRehydrateStorage: () => (state) => {
        state?.setHydrated();
      },
    }
  )
);
