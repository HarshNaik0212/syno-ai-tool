import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useUIStore } from '@/stores/uiStore';
import { useSessionStore } from '@/stores/sessionStore';
import { useChatStore } from '@/stores/chatStore';
import { useHealth, useSessions, useDatasets, useCreateSession } from '@/hooks/api';
import { cn } from '@/utils/cn';
import { formatRelative } from '@/utils/formatters';
import {
  MessageSquare,
  Database,
  Brain,
  History,
  Settings,
  ChevronLeft,
  ChevronRight,
  Activity,
  Plus,
  Upload,
  RefreshCw,
  Trash2,
  Sparkles,
} from 'lucide-react';
import toast from 'react-hot-toast';
import apiClient from '@/api/client';

const navItems = [
  { id: 'chat', label: 'Chat', icon: MessageSquare, path: '/' },
  { id: 'datasets', label: 'Datasets', icon: Database, path: '/datasets' },
  { id: 'operations', label: 'Operations', icon: History, path: '/operations' },
  { id: 'models', label: 'Models', icon: Brain, path: '/models' },
  { id: 'finetune', label: 'Fine-Tune', icon: Sparkles, path: '/finetune' },
  { id: 'settings', label: 'Settings', icon: Settings, path: '/settings' },
];

export const Sidebar: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const sidebarCollapsed = useUIStore((s) => s.sidebarCollapsed);
  const toggleSidebar = useUIStore((s) => s.toggleSidebar);
  const setActiveView = useUIStore((s) => s.setActiveView);
  const session = useSessionStore((s) => s.session);
  const setSession = useSessionStore((s) => s.setSession);
  const clearSession = useSessionStore((s) => s.clearSession);
  const { data: health } = useHealth();
  const { data: sessionsData, refetch: refetchSessions, isLoading: sessionsLoading } = useSessions();
  const { data: datasetsData } = useDatasets();
  const createSession = useCreateSession();
  const [showAllSessions, setShowAllSessions] = React.useState(false);
  const [deletingSession, setDeletingSession] = React.useState<string | null>(null);

  const isActive = (path: string) => {
    if (path === '/' && location.pathname === '/') return true;
    if (path !== '/' && location.pathname.startsWith(path)) return true;
    return false;
  };

  const handleNewChat = () => {
    createSession.mutate({}, {
      onSuccess: (data) => {
        const newSession = {
          id: data.session_id,
          active_dataset_id: null,
          created_at: data.created_at,
          updated_at: data.created_at,
          status: 'active' as const,
        };
        setSession(newSession);
        useChatStore.getState().clearHistory();
        useUIStore.getState().setActiveDataset(null);
        useUIStore.getState().setDataPreviewOpen(false);
        navigate('/');
        toast.success('New chat started');
        refetchSessions();
      },
    });
  };

  const handleSwitchSession = (sessionId: string) => {
    if (session?.id === sessionId) return;

    // Clear session-specific UI state before switching
    useUIStore.getState().setActiveDataset(null);
    useUIStore.getState().setDataPreviewOpen(false);
    
    // Switch session (loadHistory will be triggered by Chat.tsx on session.id change)
    useSessionStore.getState().restoreSessionById(sessionId);
    navigate('/');
    toast.success('Switched to previous chat');
  };

  const handleDeleteSession = async (sessionId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    
    const sessionToDelete = sessionsData?.sessions?.find((s: any) => s.id === sessionId);
    const datasetCount = sessionToDelete?.dataset_count || 0;

    setDeletingSession(sessionId);
    
    try {
      await apiClient.delete(`/sessions/${sessionId}`);
      
      // If deleting current session, create a new one
      if (session?.id === sessionId) {
        clearSession();
        handleNewChat();
      }
      
      toast.success(`Deleted chat${datasetCount > 0 ? ` and ${datasetCount} dataset(s)` : ''}`);
      refetchSessions();
    } catch (error: any) {
      toast.error(error?.response?.data?.detail || 'Failed to delete chat');
    } finally {
      setDeletingSession(null);
    }
  };

  const handleRefresh = () => {
    refetchSessions();
    toast.success('Refreshed');
  };

  const sessions = sessionsData?.sessions || [];
  const datasets = datasetsData?.datasets || [];
  const displayedSessions = showAllSessions ? sessions : sessions.slice(0, 5);
  
  // Only show chat history if there are actual sessions with data
  const hasChatHistory = sessions.length > 0;
  const hasDatasets = datasets.length > 0;

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 h-screen bg-surface border-r border-border flex flex-col transition-all duration-200 z-30',
        sidebarCollapsed ? 'w-16' : 'w-60'
      )}
    >
      {/* Logo */}
      <div className="flex items-center h-12 px-4 border-b border-border">
        <div className="flex items-center gap-2">
          <div className="h-6 w-6 rounded flex items-center justify-center">
            <img src="/logo.svg" alt="Syno AI" className="h-6 w-6" />
          </div>
          {!sidebarCollapsed && (
            <span className="text-base font-semibold text-text-primary">Syno AI</span>
          )}
        </div>
        <button
          onClick={toggleSidebar}
          className="ml-auto text-text-secondary hover:text-text-primary transition-colors"
          aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {sidebarCollapsed ? (
            <ChevronRight className="h-4 w-4" />
          ) : (
            <ChevronLeft className="h-4 w-4" />
          )}
        </button>
      </div>

      {/* Navigation */}
      {!sidebarCollapsed && (
        <nav className="flex-shrink-0 py-2 border-b border-border">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = isActive(item.path);
            return (
              <button
                key={item.id}
                onClick={() => {
                  setActiveView(item.id as Parameters<typeof setActiveView>[0]);
                  navigate(item.path);
                }}
                className={cn(
                  'w-full flex items-center gap-3 px-4 py-2 text-sm transition-colors',
                  active
                    ? 'text-text-primary bg-[#1C2128]/60 border-r-2 border-accent'
                    : 'text-text-secondary hover:text-text-primary hover:bg-[#1C2128]/30'
                )}
              >
                <Icon className="h-4 w-4 flex-shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      )}

      {!sidebarCollapsed && (
        <div className="flex-1 flex flex-col min-h-0 overflow-y-auto">
          {/* Chat History Section - Only show if sessions exist */}
          {hasChatHistory && (
            <div className="flex-shrink-0 border-b border-border">
              {/* Header */}
              <div className="flex items-center justify-between px-3 py-2 border-b border-border">
                <h3 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
                  Chat History
                </h3>
                <div className="flex items-center gap-1">
                  <button
                    onClick={handleRefresh}
                    className="p-1 rounded hover:bg-[#1C2128] text-text-secondary hover:text-text-primary transition-colors"
                    title="Refresh"
                  >
                    <RefreshCw className="h-3 w-3" />
                  </button>
                  <button
                    onClick={handleNewChat}
                    className="p-1 rounded hover:bg-accent/20 text-accent transition-colors"
                    title="New Chat"
                  >
                    <Plus className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>

              {/* Session List */}
              <div className="max-h-64 overflow-y-auto">
                {sessionsLoading ? (
                  <div className="px-3 py-4 text-center">
                    <p className="text-xs text-text-secondary">Loading...</p>
                  </div>
                ) : (
                  <div className="py-1">
                    {displayedSessions.map((s: any) => {
                      const isCurrent = session?.id === s.id;
                      const isDeleting = deletingSession === s.id;
                      const date = new Date(s.created_at);
                      const timeStr = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                      const dateStr = date.toLocaleDateString([], { month: 'short', day: 'numeric' });

                      return (
                        <div key={s.id} className="group">
                          <div className="flex items-center">
                            <button
                              onClick={() => handleSwitchSession(s.id)}
                              disabled={isDeleting}
                              className={cn(
                                'flex-1 px-3 py-2 text-left transition-colors',
                                isCurrent
                                  ? 'bg-accent/10 border-l-2 border-accent'
                                  : 'hover:bg-[#1C2128]/30',
                                isDeleting && 'opacity-50'
                              )}
                            >
                              <div className="flex items-center gap-2">
                                <MessageSquare className={cn(
                                  'h-3.5 w-3.5 flex-shrink-0',
                                  isCurrent ? 'text-accent' : 'text-text-secondary'
                                )} />
                                <div className="flex-1 min-w-0">
                                  <div className="flex items-center justify-between">
                                    <span className={cn(
                                      'text-xs font-medium truncate',
                                      isCurrent ? 'text-accent' : 'text-text-primary'
                                    )}>
                                      {isDeleting ? 'Deleting...' : (isCurrent ? 'Current Chat' : `Chat ${s.id.slice(0, 8)}`)}
                                    </span>
                                    {isCurrent && !isDeleting && (
                                      <span className="h-1.5 w-1.5 rounded-full bg-accent flex-shrink-0" />
                                    )}
                                  </div>
                                  <div className="flex items-center gap-2 mt-0.5">
                                    <span className="text-[10px] text-text-secondary">{dateStr} {timeStr}</span>
                                    {s.dataset_count > 0 && (
                                      <span className="text-[10px] text-text-secondary">
                                        {s.dataset_count} dataset{s.dataset_count > 1 ? 's' : ''}
                                      </span>
                                    )}
                                  </div>
                                </div>
                              </div>
                            </button>
                            
                            {/* Delete button - shows on hover */}
                            <button
                              onClick={(e) => handleDeleteSession(s.id, e)}
                              disabled={isDeleting}
                              className="opacity-0 group-hover:opacity-100 p-1.5 mr-1 rounded hover:bg-error/10 text-text-secondary hover:text-error transition-all"
                              title="Delete chat"
                            >
                              <Trash2 className={cn('h-3 w-3', isDeleting && 'animate-spin')} />
                            </button>
                          </div>
                        </div>
                      );
                    })}

                    {sessions.length > 5 && (
                      <button
                        onClick={() => setShowAllSessions(!showAllSessions)}
                        className="w-full px-3 py-2 text-xs text-accent hover:text-accent/80 transition-colors text-center"
                      >
                        {showAllSessions ? 'Show less' : `Show all (${sessions.length})`}
                      </button>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Datasets Section - Only show if datasets exist */}
          {hasDatasets && (
            <div className="flex-shrink-0 border-b border-border">
              <div className="flex items-center justify-between px-3 py-2 border-b border-border">
                <h3 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
                  Datasets
                </h3>
                <span className="text-[10px] text-text-secondary">{datasets.length}</span>
              </div>
              <div className="max-h-48 overflow-y-auto">
                <div className="py-1">
                  {datasets.slice(0, 8).map((ds: any) => (
                    <div
                      key={ds.id}
                      className="px-3 py-1.5 flex items-center gap-2 hover:bg-[#1C2128]/30 transition-colors"
                    >
                      <Database className="h-3 w-3 text-text-secondary flex-shrink-0" />
                      <div className="flex-1 min-w-0">
                        <p className="text-xs text-text-primary truncate">{ds.name}</p>
                        <p className="text-[10px] text-text-secondary">
                          {ds.rows?.toLocaleString()} rows × {ds.columns} cols
                        </p>
                      </div>
                    </div>
                  ))}
                  {datasets.length > 8 && (
                    <div className="px-3 py-1 text-center">
                      <span className="text-[10px] text-text-secondary">+{datasets.length - 8} more</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Footer */}
      {!sidebarCollapsed && (
        <div className="border-t border-border p-3 space-y-2">
          <div className="flex items-center gap-2">
            <Activity className={cn(
              'h-3 w-3',
              health?.status === 'healthy' ? 'text-success' :
              health?.status === 'degraded' ? 'text-warning' : 'text-error'
            )} />
            <span className="text-xs text-text-secondary capitalize">
              {health?.status || 'Checking...'}
            </span>
          </div>

          {session && (
            <div className="space-y-1">
              <div className="text-xs text-text-secondary">
                Session: <span className="text-text-primary font-mono text-xs">{session.id.slice(0, 8)}</span>
              </div>
              <div className="text-xs text-text-secondary">
                Created {formatRelative(session.created_at)}
              </div>
            </div>
          )}
        </div>
      )}

      {sidebarCollapsed && (
        <div className="border-t border-border p-3 flex justify-center">
          <div className={cn(
            'h-2 w-2 rounded-full',
            health?.status === 'healthy' ? 'bg-success' :
            health?.status === 'degraded' ? 'bg-warning' : 'bg-error'
          )} />
        </div>
      )}
    </aside>
  );
};
