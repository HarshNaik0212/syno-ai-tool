import { FinetunedModels } from '@/components/finetuning/FinetunedModels';

export const ModelsPage: React.FC = () => {
  return (
    <div className="flex-1 flex flex-col min-w-0 bg-background h-full">
      <div className="flex-1 overflow-y-auto">
        <FinetunedModels />
      </div>
    </div>
  );
};
