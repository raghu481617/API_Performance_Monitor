import { create } from 'zustand';

export const useProjectStore = create((set) => ({
  selectedProjectId: null,
  setSelectedProjectId: (id) => {
    const cleanId = (id === 'null' || id === 'undefined') ? null : id;
    set({ selectedProjectId: cleanId });
  },
}));
