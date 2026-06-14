import React, { useEffect, useCallback } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Sidebar } from '@/components/layout/Sidebar';
import { TopBar } from '@/components/layout/TopBar';
import { RightPanel } from '@/components/layout/RightPanel';
import { ChatPage } from '@/pages/Chat';
import { Dashboard } from '@/pages/Dashboard';
import { DatasetsPage } from '@/pages/Datasets';
import { OperationsPage } from '@/pages/Operations';
import { ModelsPage } from '@/pages/Models';
import { SettingsPage } from '@/pages/Settings';
import { FineTuningPage } from '@/components/finetuning/FineTuningPage';
import { useUIStore } from '@/stores/uiStore';
import { useSessionStore } from '@/stores/sessionStore';
import { cn } from '@/utils/cn';

// Create QueryClient
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 2,
      refetchOnWindowFocus: false,
      staleTime: 30_000,
    },
  },
});

// Layout component that handles responsive structure
const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const sidebarCollapsed = useUIStore((s) => s.sidebarCollapsed);
  const rightPanelOpen = useUIStore((s) => s.rightPanelOpen);
  const dataPreviewOpen = useUIStore((s) => s.dataPreviewOpen);

  return (
    <div className="h-screen flex overflow-hidden">
      {/* Sidebar */}
      <Sidebar />

      {/* Main content area */}
      <div
        className={cn(
          'flex-1 flex flex-col min-w-0 transition-all duration-200',
          sidebarCollapsed ? 'ml-16' : 'ml-60'
        )}
      >
        {/* Top bar */}
        <TopBar />

        {/* Content area */}
        <div className="flex-1 flex min-h-0">
          {/* Main content */}
          <div className="flex-1 flex flex-col min-w-0">{children}</div>

          {/* Right panel */}
          {rightPanelOpen && <RightPanel />}
        </div>
      </div>
    </div>
  );
};

// Keyboard shortcuts hook
function useKeyboardShortcuts() {
  const setChatFocused = useUIStore((s) => s.setChatFocused);
  const setShowUploadModal = useUIStore((s) => s.setShowUploadModal);
  const toggleRightPanel = useUIStore((s) => s.toggleRightPanel);

  const handleKeyDown = useCallback(
    (e: KeyboardEvent) => {
      // Cmd/Ctrl + K: Focus chat (could be extended to command palette)
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setChatFocused(true);
      }

      // Cmd/Ctrl + U: Open upload
      if ((e.metaKey || e.ctrlKey) && e.key === 'u') {
        e.preventDefault();
        setShowUploadModal(true);
      }

      // Cmd/Ctrl + B: Toggle right panel
      if ((e.metaKey || e.ctrlKey) && e.key === 'b') {
        e.preventDefault();
        toggleRightPanel();
      }

      // Escape: Reset chat focus
      if (e.key === 'Escape') {
        setChatFocused(false);
      }
    },
    [setChatFocused, setShowUploadModal, toggleRightPanel]
  );

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);
}

// Session initializer
function SessionInitializer() {
  const restoreSession = useSessionStore((s) => s.restoreSession);

  useEffect(() => {
    restoreSession();
  }, []);

  return null;
}

// App content with routes
function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<ChatPage />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/upload" element={<ChatPage />} />
      <Route path="/datasets" element={<DatasetsPage />} />
      <Route path="/operations" element={<OperationsPage />} />
      <Route path="/models" element={<ModelsPage />} />
      <Route path="/finetune" element={<FineTuningPage />} />
      <Route path="/settings" element={<SettingsPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

// Main App component
function AppContent() {
  useKeyboardShortcuts();

  return (
    <Layout>
      <AppRoutes />
    </Layout>
  );
}

// Root App with providers
export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <SessionInitializer />
        <AppContent />
        <Toaster
          position="bottom-right"
          toastOptions={{
            duration: 3000,
            style: {
              background: '#141414',
              color: '#E5E5E5',
              border: '1px solid #262626',
              borderRadius: '4px',
              fontSize: '14px',
            },
            success: {
              iconTheme: {
                primary: '#10B981',
                secondary: '#141414',
              },
            },
            error: {
              iconTheme: {
                primary: '#EF4444',
                secondary: '#141414',
              },
            },
          }}
        />
      </BrowserRouter>
    </QueryClientProvider>
  );
}
