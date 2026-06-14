import React from 'react';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { useUIStore } from '@/stores/uiStore';
import { useSessionStore } from '@/stores/sessionStore';
import { useHealth } from '@/hooks/api';
import { formatDate } from '@/utils/formatters';
import {
  Settings,
  Moon,
  Sun,
  Bell,
  Trash2,
  RefreshCw,
  Info,
  Key,
  Database,
  Clock,
} from 'lucide-react';

export const SettingsPage: React.FC = () => {
  const resetUI = useUIStore((s) => s.reset);
  const clearSession = useSessionStore((s) => s.clearSession);
  const session = useSessionStore((s) => s.session);
  const { data: health } = useHealth();

  return (
    <div className="p-4 space-y-4">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-semibold text-text-primary">Settings</h1>
        <p className="text-sm text-text-secondary mt-0.5">
          Manage your preferences and view system information.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {/* Preferences */}
        <Card title="Preferences">
          <div className="space-y-3">
            <div className="flex items-center justify-between py-2 border-b border-border">
              <div className="flex items-center gap-3">
                <Database className="h-4 w-4 text-text-secondary" />
                <div>
                  <div className="text-sm text-text-primary">Active Dataset</div>
                  <div className="text-xs text-text-secondary">Currently selected dataset</div>
                </div>
              </div>
              <Badge variant="neutral">Default</Badge>
            </div>
            <div className="flex items-center justify-between py-2 border-b border-border">
              <div className="flex items-center gap-3">
                <Clock className="h-4 w-4 text-text-secondary" />
                <div>
                  <div className="text-sm text-text-primary">Auto-refresh</div>
                  <div className="text-xs text-text-secondary">Refresh data periodically</div>
                </div>
              </div>
              <Badge variant="success">On</Badge>
            </div>
            <div className="flex items-center justify-between py-2">
              <div className="flex items-center gap-3">
                <Bell className="h-4 w-4 text-text-secondary" />
                <div>
                  <div className="text-sm text-text-primary">Notifications</div>
                  <div className="text-xs text-text-secondary">Show toast notifications</div>
                </div>
              </div>
              <Badge variant="success">On</Badge>
            </div>
          </div>
        </Card>

        {/* Session Info */}
        <Card title="Session Information">
          {session ? (
            <div className="space-y-3">
              <div>
                <div className="text-xs text-text-secondary mb-1">Session ID</div>
                <div className="text-sm font-mono text-text-primary bg-background rounded p-2">
                  {session.id}
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <div className="text-xs text-text-secondary">Created</div>
                  <div className="text-sm text-text-primary">{formatDate(session.created_at)}</div>
                </div>
                <div>
                  <div className="text-xs text-text-secondary">Updated</div>
                  <div className="text-sm text-text-primary">{formatDate(session.updated_at)}</div>
                </div>
              </div>
              <div>
                <div className="text-xs text-text-secondary">Status</div>
                <Badge
                  variant={session.status === 'active' ? 'success' : session.status === 'error' ? 'error' : 'neutral'}
                  dot
                >
                  {session.status}
                </Badge>
              </div>
            </div>
          ) : (
            <div className="text-center py-4">
              <p className="text-sm text-text-secondary">No active session</p>
            </div>
          )}
        </Card>

        {/* System Information */}
        <Card title="System Information">
          <div className="space-y-3">
            <div className="flex items-center justify-between py-2 border-b border-border">
              <div className="flex items-center gap-3">
                <Info className="h-4 w-4 text-text-secondary" />
                <span className="text-sm text-text-primary">Backend Status</span>
              </div>
              <Badge
                variant={
                  health?.status === 'healthy'
                    ? 'success'
                    : health?.status === 'degraded'
                    ? 'warning'
                    : 'error'
                }
                dot
              >
                {health?.status || 'Unknown'}
              </Badge>
            </div>
            {health && (
              <>
                <div className="flex items-center justify-between py-2 border-b border-border">
                  <span className="text-sm text-text-primary">Version</span>
                  <span className="text-sm font-mono text-text-secondary">{health.version}</span>
                </div>
                <div className="flex items-center justify-between py-2">
                  <span className="text-sm text-text-primary">Uptime</span>
                  <span className="text-sm text-text-secondary">
                    {health?.uptime_seconds
                      ? `${Math.floor(health.uptime_seconds / 3600)}h ${Math.floor((health.uptime_seconds % 3600) / 60)}m`
                      : '--'}
                  </span>
                </div>
              </>
            )}
          </div>
        </Card>

        {/* Danger Zone */}
        <Card title="Danger Zone">
          <div className="space-y-2">
            <p className="text-sm text-text-secondary">
              These actions cannot be undone. Please be careful.
            </p>
            <div className="flex items-center gap-2">
              <Button
                variant="secondary"
                size="sm"
                leftIcon={<RefreshCw className="h-3.5 w-3.5" />}
                onClick={() => {
                  resetUI();
                  window.location.reload();
                }}
              >
                Reset UI Settings
              </Button>
              <Button
                variant="danger"
                size="sm"
                leftIcon={<Trash2 className="h-3.5 w-3.5" />}
                onClick={() => {
                  if (confirm('Clear session and reload?')) {
                    clearSession();
                    window.location.reload();
                  }
                }}
              >
                Clear Session
              </Button>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};
