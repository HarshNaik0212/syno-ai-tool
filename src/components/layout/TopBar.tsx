import React from 'react';
import { useUIStore } from '@/stores/uiStore';
import { useSessionStore } from '@/stores/sessionStore';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { PanelRightClose, PanelRightOpen, Download, Settings2 } from 'lucide-react';

export const TopBar: React.FC = () => {
  const rightPanelOpen = useUIStore((s) => s.rightPanelOpen);
  const toggleRightPanel = useUIStore((s) => s.toggleRightPanel);
  const activeDataset = useUIStore((s) => s.activeDataset);
  const session = useSessionStore((s) => s.session);

  return (
    <header className="h-12 bg-surface border-b border-border flex items-center px-4 gap-3 flex-shrink-0">
      {/* Dataset name */}
      <div className="flex-1 flex items-center gap-3 min-w-0">
        <h1 className="text-base font-semibold text-text-primary truncate">
          {activeDataset?.name || 'No active dataset'}
        </h1>
        {activeDataset && (
          <Badge variant="info" dot>
            Active
          </Badge>
        )}
        {!activeDataset && session && (
          <span className="text-sm text-text-secondary">
            Upload a dataset to get started
          </span>
        )}
      </div>

      {/* Actions */}
      {activeDataset && (
        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="sm"
            leftIcon={<Download className="h-3.5 w-3.5" />}
          >
            Export
          </Button>
          <Button
            variant="ghost"
            size="sm"
            leftIcon={<Settings2 className="h-3.5 w-3.5" />}
          >
            Settings
          </Button>
        </div>
      )}

      {/* Toggle right panel */}
      <Button
        variant="ghost"
        size="sm"
        onClick={toggleRightPanel}
        aria-label={rightPanelOpen ? 'Close right panel' : 'Open right panel'}
      >
        {rightPanelOpen ? (
          <PanelRightClose className="h-4 w-4" />
        ) : (
          <PanelRightOpen className="h-4 w-4" />
        )}
      </Button>
    </header>
  );
};
