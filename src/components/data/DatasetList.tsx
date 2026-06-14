import React from 'react';
import { useAllDatasets, useSetActiveDataset, useDeleteDataset } from '@/hooks/api';
import { useUIStore } from '@/stores/uiStore';
import { Table } from '@/components/common/Table';
import { Badge } from '@/components/common/Badge';
import { Button } from '@/components/common/Button';
import { LoadingState } from '@/components/common/LoadingState';
import { Card } from '@/components/common/Card';
import { formatBytes, formatNumber, formatDate } from '@/utils/formatters';
import { cn } from '@/utils/cn';
import {
  Search,
  Download,
  Trash2,
  Filter,
} from 'lucide-react';
import toast from 'react-hot-toast';
import apiClient from '@/api/client';

export const DatasetList: React.FC = () => {
  const { data, isLoading } = useAllDatasets();
  const setActive = useSetActiveDataset();
  const deleteDatasetMutation = useDeleteDataset();
  const setActiveView = useUIStore((s) => s.setActiveView);
  const [searchTerm, setSearchTerm] = React.useState('');
  const [formatFilter, setFormatFilter] = React.useState<string>('all');

  const datasets = data?.datasets || [];

  const filtered = datasets.filter((d) => {
    const matchesSearch = d.name.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesFormat = formatFilter === 'all' || d.format === formatFilter;
    return matchesSearch && matchesFormat;
  });

  const handleDelete = async (d: any) => {
    if (!confirm(`Delete "${d.name}"? This cannot be undone.`)) return;

    try {
      // Delete the session that owns this dataset
      await apiClient.delete(`/sessions/${d.session_id}`);
      toast.success('Dataset deleted');
      // Refetch all datasets
      window.location.reload();
    } catch (error: any) {
      toast.error(error?.response?.data?.detail || 'Failed to delete dataset');
    }
  };

  const rows = filtered.map((d) => [
    <div className="flex items-center gap-2" key={d.id}>
      <span className="font-medium text-text-primary">{d.name}</span>
      {d.is_synthetic && <Badge variant="neutral">Synthetic</Badge>}
    </div>,
    <Badge variant="neutral">{d.format.toUpperCase()}</Badge>,
    <span className="font-mono text-text-secondary">{formatNumber(d.rows)}</span>,
    <span className="font-mono text-text-secondary">{d.columns}</span>,
    <span className="text-text-secondary">{formatBytes(d.rows * d.columns * 8)}</span>,
    <span className="text-text-secondary">{formatDate(d.created_at)}</span>,
    <div className="flex items-center gap-1">
      <Button
        variant="ghost"
        size="sm"
        title="Download"
      >
        <Download className="h-3.5 w-3.5" />
      </Button>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => handleDelete(d)}
        title="Delete"
      >
        <Trash2 className="h-3.5 w-3.5 text-error" />
      </Button>
    </div>,
  ]);

  return (
    <div className="p-4 space-y-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-text-primary">All Datasets</h2>
        <span className="text-sm text-text-secondary">{datasets.length} total</span>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search datasets..."
            className="w-full rounded bg-surface border border-border pl-8 pr-3 py-1.5 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-accent/50"
          />
        </div>
        <div className="relative">
          <select
            value={formatFilter}
            onChange={(e) => setFormatFilter(e.target.value)}
            className="appearance-none rounded bg-surface border border-border px-3 py-1.5 pr-8 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent/50"
          >
            <option value="all">All formats</option>
            <option value="csv">CSV</option>
            <option value="parquet">Parquet</option>
            <option value="excel">Excel</option>
          </select>
          <Filter className="absolute right-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary pointer-events-none" />
        </div>
      </div>

      {/* Table */}
      <Card>
        {isLoading ? (
          <LoadingState variant="table" rows={5} cols={7} />
        ) : filtered.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-text-secondary">
              {datasets.length === 0 ? 'No datasets uploaded yet' : 'No datasets match your filters'}
            </p>
          </div>
        ) : (
          <Table
            headers={['Name', 'Format', 'Rows', 'Columns', 'Size', 'Created', 'Actions']}
            rows={rows}
          />
        )}
      </Card>
    </div>
  );
};
