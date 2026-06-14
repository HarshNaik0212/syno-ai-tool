import { create } from 'zustand';
import type { Dataset } from '@/types';

interface UIState {
  // Layout
  sidebarCollapsed: boolean;
  rightPanelOpen: boolean;
  rightPanelWidth: number;
  
  // Active selections
  activeDataset: Dataset | null;
  activeView: 'chat' | 'datasets' | 'operations' | 'models' | 'settings' | 'upload';
  
  // UI toggles
  dataPreviewOpen: boolean;
  showUploadModal: boolean;
  uploadProgress: number;
  uploadFile: string | null;
  
  // Keyboard
  isChatFocused: boolean;
  
  // Actions
  toggleSidebar: () => void;
  toggleRightPanel: () => void;
  setRightPanelOpen: (open: boolean) => void;
  setActiveDataset: (dataset: Dataset | null) => void;
  setActiveView: (view: UIState['activeView']) => void;
  toggleDataPreview: () => void;
  setDataPreviewOpen: (open: boolean) => void;
  setShowUploadModal: (show: boolean) => void;
  setUploadProgress: (progress: number) => void;
  setUploadFile: (file: string | null) => void;
  setChatFocused: (focused: boolean) => void;
  reset: () => void;
  persist: () => void;
}

const STORAGE_KEY = 'syno_ai_ui_state';

const defaultState = {
  sidebarCollapsed: false,
  rightPanelOpen: true,
  rightPanelWidth: 280,
  activeDataset: null as Dataset | null,
  activeView: 'chat' as UIState['activeView'],
  dataPreviewOpen: false,
  showUploadModal: false,
  uploadProgress: 0,
  uploadFile: null as string | null,
  isChatFocused: false,
};

function loadPersistedState(): Partial<UIState> {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      const parsed = JSON.parse(stored);
      return {
        sidebarCollapsed: parsed.sidebarCollapsed ?? defaultState.sidebarCollapsed,
        rightPanelOpen: parsed.rightPanelOpen ?? defaultState.rightPanelOpen,
        activeView: parsed.activeView ?? defaultState.activeView,
        dataPreviewOpen: parsed.dataPreviewOpen ?? defaultState.dataPreviewOpen,
      };
    }
  } catch {
    // Ignore parse errors
  }
  return defaultState;
}

const persisted = loadPersistedState();

export const useUIStore = create<UIState>((set, get) => ({
  ...defaultState,
  ...persisted,

  toggleSidebar: () => {
    const next = !get().sidebarCollapsed;
    set({ sidebarCollapsed: next });
    get().persist();
  },

  toggleRightPanel: () => {
    const next = !get().rightPanelOpen;
    set({ rightPanelOpen: next });
    get().persist();
  },

  setRightPanelOpen: (open) => {
    set({ rightPanelOpen: open });
    get().persist();
  },

  setActiveDataset: (dataset) => set({ activeDataset: dataset }),

  setActiveView: (view) => {
    set({ activeView: view });
    get().persist();
  },

  toggleDataPreview: () => {
    set({ dataPreviewOpen: !get().dataPreviewOpen });
  },

  setDataPreviewOpen: (open) => set({ dataPreviewOpen: open }),

  setShowUploadModal: (show) => set({ showUploadModal: show }),

  setUploadProgress: (progress) => set({ uploadProgress: progress }),

  setUploadFile: (file) => set({ uploadFile: file }),

  setChatFocused: (focused) => set({ isChatFocused: focused }),

  reset: () => {
    localStorage.removeItem(STORAGE_KEY);
    set(defaultState);
  },

  persist: () => {
    const { sidebarCollapsed, rightPanelOpen, activeView, dataPreviewOpen } = get();
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ sidebarCollapsed, rightPanelOpen, activeView, dataPreviewOpen })
    );
  },
}));
