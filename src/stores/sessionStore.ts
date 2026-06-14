import { create } from 'zustand';
import type { Session } from '@/types';

interface SessionState {
  session: Session | null;
  isLoading: boolean;
  error: string | null;

  setSession: (session: Session) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearSession: () => void;
  persistSession: () => void;
  restoreSession: () => void;
  restoreSessionById: (sessionId: string) => void;
}

const STORAGE_KEY = 'syno_ai_session';

export const useSessionStore = create<SessionState>((set, get) => ({
  session: null,
  isLoading: false,
  error: null,

  setSession: (session) => {
    set({ session, error: null });
    get().persistSession();
  },

  setLoading: (loading) => set({ isLoading: loading }),

  setError: (error) => set({ error }),

  clearSession: () => {
    localStorage.removeItem(STORAGE_KEY);
    set({ session: null, error: null });
  },

  persistSession: () => {
    const { session } = get();
    if (session) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
      if (session.id) {
        localStorage.setItem('syno_session_id', session.id);
      }
    }
  },

  restoreSession: () => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      try {
        const session = JSON.parse(stored) as Session;
        set({ session });
        if (session.id) {
          localStorage.setItem('syno_session_id', session.id);
        }
      } catch {
        localStorage.removeItem(STORAGE_KEY);
      }
    }
  },

  restoreSessionById: (sessionId: string) => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      try {
        const session = JSON.parse(stored) as Session;
        if (session.id === sessionId) {
          set({ session });
          localStorage.setItem('syno_session_id', sessionId);
          return;
        }
      } catch {
        // ignore
      }
    }
    // If not in localStorage, create minimal session
    const minimalSession: Session = {
      id: sessionId,
      active_dataset_id: null,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      status: 'active',
    };
    set({ session: minimalSession });
    localStorage.setItem('syno_session_id', sessionId);
  },
}));
