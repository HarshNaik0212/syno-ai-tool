import React from 'react';
import { cn } from '@/utils/cn';
import { formatDistanceToNow } from 'date-fns';
import type { ChatMessage } from '@/types/chat';
import { Info, CheckCircle, AlertTriangle, XCircle, Upload } from 'lucide-react';

interface SystemMessageProps {
  message: ChatMessage;
  className?: string;
}

export const SystemMessage: React.FC<SystemMessageProps> = ({ message, className }) => {
  const uploadMetadata = message.metadata?.upload;
  const isUpload = !!uploadMetadata;

  const getIcon = () => {
    if (isUpload) {
      switch (uploadMetadata.uploadState) {
        case 'uploading':
        case 'processing':
          return <Upload className="h-3.5 w-3.5 text-accent animate-pulse" />;
        case 'completed':
          return <CheckCircle className="h-3.5 w-3.5 text-success" />;
        case 'failed':
          return <XCircle className="h-3.5 w-3.5 text-error" />;
        default:
          return <Info className="h-3.5 w-3.5 text-text-secondary" />;
      }
    }

    if (message.status === 'error') {
      return <AlertTriangle className="h-3.5 w-3.5 text-warning" />;
    }

    return <Info className="h-3.5 w-3.5 text-text-secondary" />;
  };

  const getBackgroundColor = () => {
    if (isUpload) {
      switch (uploadMetadata.uploadState) {
        case 'uploading':
        case 'processing':
          return 'bg-accent/5 border-accent/20';
        case 'completed':
          return 'bg-success/5 border-success/20';
        case 'failed':
          return 'bg-error/5 border-error/20';
        default:
          return 'bg-[#1C2128] border-border';
      }
    }

    if (message.status === 'error') {
      return 'bg-warning/5 border-warning/20';
    }

    return 'bg-[#1C2128] border-border';
  };

  return (
    <div className={cn('flex justify-center animate-fade-in', className)}>
      <div className={cn(
        'max-w-md w-full rounded px-3 py-2 text-xs border',
        getBackgroundColor()
      )}>
        <div className="flex items-start gap-2">
          <div className="flex-shrink-0 mt-0.5">
            {getIcon()}
          </div>
          <div className="flex-1 min-w-0">
            <div className="text-text-primary">
              {isUpload ? (
                <div>
                  {/* Upload progress bar */}
                  {uploadMetadata.uploadState === 'uploading' && (
                    <div className="mb-1.5">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium truncate">
                          Uploading {uploadMetadata.filename}...
                        </span>
                        <span className="text-text-secondary ml-2 flex-shrink-0">
                          {uploadMetadata.progress}%
                        </span>
                      </div>
                      <div className="h-1.5 bg-[#0E1117] rounded-full overflow-hidden">
                        <div
                          className="h-full bg-accent transition-all duration-300 ease-out"
                          style={{ width: `${uploadMetadata.progress}%` }}
                        />
                      </div>
                      {uploadMetadata.uploadSpeed && (
                        <div className="text-text-secondary mt-1">
                          {uploadMetadata.uploadSpeed}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Upload completed */}
                  {uploadMetadata.uploadState === 'completed' && (
                    <div className="text-success">
                      <span className="font-medium">{message.content}</span>
                    </div>
                  )}

                  {/* Upload failed */}
                  {uploadMetadata.uploadState === 'failed' && (
                    <div>
                      <div className="text-error font-medium">
                        Upload failed: {uploadMetadata.filename}
                      </div>
                      {uploadMetadata.error && (
                        <div className="text-error/70 mt-0.5 text-[10px]">
                          {uploadMetadata.error}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                <span>{message.content}</span>
              )}
            </div>
            <div className="text-text-secondary mt-1 text-[10px]">
              {formatDistanceToNow(new Date(message.timestamp), { addSuffix: true })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
