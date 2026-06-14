import React from 'react';
import { cn } from '@/utils/cn';

interface Chart {
  type: string;
  title: string;
  column?: string;
  image_base64: string;
}

interface StatsChartsProps {
  charts: Chart[];
  className?: string;
}

export const StatsCharts: React.FC<StatsChartsProps> = ({ charts, className }) => {
  if (!charts || charts.length === 0) {
    return null;
  }

  return (
    <div className={cn('space-y-4', className)}>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {charts.map((chart, index) => (
          <div
            key={index}
            className="bg-surface border border-border rounded-lg overflow-hidden shadow-card"
          >
            <div className="px-3 py-2 border-b border-border">
              <h4 className="text-sm font-semibold text-text-primary">{chart.title}</h4>
              {chart.column && (
                <p className="text-xs text-text-secondary mt-0.5">Column: {chart.column}</p>
              )}
            </div>
            <div className="p-3 bg-background">
              <img
                src={`data:image/png;base64,${chart.image_base64}`}
                alt={chart.title}
                className="w-full h-auto rounded"
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
