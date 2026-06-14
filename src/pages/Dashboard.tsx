import React from 'react';
import { useDatasets, useOperations, useModels } from '@/hooks/api';
import { useUIStore } from '@/stores/uiStore';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import { Button } from '@/components/common/Button';
import { LoadingState } from '@/components/common/LoadingState';
import { Table } from '@/components/common/Table';
import { formatBytes, formatNumber, formatDate, getOperationLabel } from '@/utils/formatters';
import {
  Database,
  History,
  Brain,
  Upload,
  MessageSquare,
  TrendingUp,
  ArrowRight,
} from 'lucide-react';

const StatCard: React.FC<{
  icon: React.ReactNode;
  label: string;
  value: string | number;
  subtext?: string;
  onClick?: () => void;
}> = ({ icon, label, value, subtext, onClick }) => (
  <Card className={onClick ? 'cursor-pointer hover:border-[#30363D] transition-colors' : ''}>
    <div className="flex items-center gap-3">
      <div className="h-10 w-10 rounded bg-accent/10 flex items-center justify-center text-accent">
        {icon}
      </div>
      <div className="flex-1" onClick={onClick}>
        <div className="text-sm text-text-secondary">{label}</div>
        <div className="text-xl font-semibold text-text-primary">{value}</div>
        {subtext && <div className="text-xs text-text-secondary mt-0.5">{subtext}</div>}
      </div>
    </div>
  </Card>
);

export const Dashboard: React.FC = () => {
  const setActiveView = useUIStore((s) => s.setActiveView);
  const { data: datasetsData, isLoading: datasetsLoading } = useDatasets();
  const { data: operationsData, isLoading: operationsLoading } = useOperations({ limit: 5 });
  const { data: modelsData, isLoading: modelsLoading } = useModels();

  const datasets = datasetsData?.datasets || [];
  const operations = operationsData?.operations || [];
  const models = modelsData?.models || [];
  const activeDataset = datasets.find((d) => d.is_active);

  return (
    <div className="p-4 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-text-primary">Dashboard</h1>
          <p className="text-sm text-text-secondary mt-0.5">
            Welcome back! Here's what's happening with your data.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="primary" leftIcon={<Upload className="h-4 w-4" />} onClick={() => setActiveView('upload')}>
            Upload Data
          </Button>
          <Button variant="secondary" leftIcon={<MessageSquare className="h-4 w-4" />} onClick={() => setActiveView('chat')}>
            Start Chat
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-3">
        <StatCard
          icon={<Database className="h-5 w-5" />}
          label="Total Datasets"
          value={datasets.length}
          subtext={activeDataset ? `"${activeDataset.name}" is active` : 'No active dataset'}
          onClick={() => setActiveView('datasets')}
        />
        <StatCard
          icon={<History className="h-5 w-5" />}
          label="Operations"
          value={operations.length}
          subtext={
            operations.length > 0
              ? `Last: ${getOperationLabel(operations[0].type)}`
              : 'No operations yet'
          }
          onClick={() => setActiveView('operations')}
        />
        <StatCard
          icon={<Brain className="h-5 w-5" />}
          label="Models"
          value={models.length}
          subtext={
            models.length > 0
              ? `${models.filter((m) => m.status === 'ready').length} ready`
              : 'No models trained'
          }
          onClick={() => setActiveView('models')}
        />
        <StatCard
          icon={<TrendingUp className="h-5 w-5" />}
          label="Data Quality"
          value={activeDataset ? `${activeDataset.quality_score ?? 0}%` : '—'}
          subtext="Average quality score"
        />
      </div>

      {/* Quick Actions */}
      <Card title="Quick Actions">
        <div className="grid grid-cols-4 gap-2">
          <Button variant="secondary" className="justify-start" onClick={() => setActiveView('upload')}>
            <Upload className="h-4 w-4 mr-2" />
            Upload CSV
          </Button>
          <Button variant="secondary" className="justify-start" onClick={() => setActiveView('chat')}>
            <MessageSquare className="h-4 w-4 mr-2" />
            Clean Data
          </Button>
          <Button variant="secondary" className="justify-start">
            <Brain className="h-4 w-4 mr-2" />
            Train Model
          </Button>
          <Button variant="secondary" className="justify-start">
            <TrendingUp className="h-4 w-4 mr-2" />
            View Analytics
          </Button>
        </div>
      </Card>

      {/* Recent Activity */}
      <div className="grid grid-cols-2 gap-3">
        {/* Recent Operations */}
        <Card title="Recent Operations" action={
          <Button variant="ghost" size="sm" onClick={() => setActiveView('operations')}>
            View All <ArrowRight className="h-3 w-3 ml-1" />
          </Button>
        }>
          {operationsLoading ? (
            <LoadingState variant="skeleton" rows={4} cols={2} />
          ) : operations.length === 0 ? (
            <div className="text-center py-6">
              <p className="text-sm text-text-secondary">No operations yet</p>
              <Button variant="ghost" size="sm" className="mt-2" onClick={() => setActiveView('chat')}>
                Start chatting to run operations
              </Button>
            </div>
          ) : (
            <div className="space-y-2">
              {operations.slice(0, 5).map((op) => (
                <div key={op.id} className="flex items-center justify-between py-1.5">
                  <div className="flex items-center gap-2">
                    <Badge
                      variant={
                        op.status === 'completed'
                          ? 'success'
                          : op.status === 'failed'
                          ? 'error'
                          : 'warning'
                      }
                    >
                      {op.status}
                    </Badge>
                    <span className="text-sm text-text-primary">
                      {getOperationLabel(op.type)}
                    </span>
                  </div>
                  <span className="text-xs text-text-secondary">{formatDate(op.created_at)}</span>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Recent Datasets */}
        <Card title="Recent Datasets" action={
          <Button variant="ghost" size="sm" onClick={() => setActiveView('datasets')}>
            View All <ArrowRight className="h-3 w-3 ml-1" />
          </Button>
        }>
          {datasetsLoading ? (
            <LoadingState variant="skeleton" rows={4} cols={3} />
          ) : datasets.length === 0 ? (
            <div className="text-center py-6">
              <p className="text-sm text-text-secondary">No datasets uploaded</p>
              <Button variant="ghost" size="sm" className="mt-2" onClick={() => setActiveView('upload')}>
                Upload your first dataset
              </Button>
            </div>
          ) : (
            <Table
              headers={['Name', 'Rows', 'Format']}
              rows={datasets.slice(0, 5).map((d) => [
                <span key={d.id} className="font-medium">{d.name}</span>,
                <span className="font-mono">{formatNumber(d.rows)}</span>,
                <Badge variant="neutral">{d.format.toUpperCase()}</Badge>,
              ])}
            />
          )}
        </Card>
      </div>
    </div>
  );
};
