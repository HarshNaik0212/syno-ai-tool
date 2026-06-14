import React from 'react';
import { useModels, useDeleteModel } from '@/hooks/api';
import { ModelCard } from './ModelCard';
import { LoadingState } from '@/components/common/LoadingState';
import { Button } from '@/components/common/Button';
import { Search, Filter, Plus } from 'lucide-react';

export const ModelRegistry: React.FC = () => {
  const { data, isLoading } = useModels();
  const deleteModel = useDeleteModel();
  const [searchTerm, setSearchTerm] = React.useState('');
  const [typeFilter, setTypeFilter] = React.useState<string>('all');

  const models = data?.models || [];

  const filtered = models.filter((m) => {
    const matchesSearch = m.name.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesType = typeFilter === 'all' || m.type === typeFilter;
    return matchesSearch && matchesType;
  });

  const modelTypes = Array.from(new Set(models.map((m) => m.type)));

  return (
    <div className="p-4 space-y-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-text-primary">Model Registry</h2>
        <Button variant="primary" leftIcon={<Plus className="h-4 w-4" />}>
          Train New Model
        </Button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search models..."
            className="w-full rounded bg-surface border border-border pl-8 pr-3 py-1.5 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-accent/50"
          />
        </div>
        <div className="relative">
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="appearance-none rounded bg-surface border border-border px-3 py-1.5 pr-8 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent/50"
          >
            <option value="all">All types</option>
            {modelTypes.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </select>
          <Filter className="absolute right-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary pointer-events-none" />
        </div>
      </div>

      {/* Model Grid */}
      {isLoading ? (
        <LoadingState variant="skeleton" rows={3} cols={3} />
      ) : filtered.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-text-secondary">
            {models.length === 0 ? 'No models trained yet' : 'No models match your filters'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {filtered.map((model) => (
            <ModelCard
              key={model.id}
              model={model}
              onDelete={(id) => deleteModel.mutate(id)}
            />
          ))}
        </div>
      )}
    </div>
  );
};
