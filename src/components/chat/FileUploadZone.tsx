import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { cn } from '@/utils/cn';
import { Upload, FileText, AlertTriangle } from 'lucide-react';
import { isValidFileType, isValidFileSize } from '@/utils/validators';
import { formatBytes } from '@/utils/formatters';

interface FileUploadZoneProps {
  onFileSelect: (file: File) => void;
  isUploading: boolean;
  uploadProgress: number;
  className?: string;
  maxSizeMB?: number;
}

export const FileUploadZone: React.FC<FileUploadZoneProps> = ({
  onFileSelect,
  isUploading,
  uploadProgress,
  className,
  maxSizeMB = 500,
}) => {
  const [error, setError] = React.useState<string | null>(null);
  const [dragActive, setDragActive] = React.useState(false);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      setError(null);
      if (acceptedFiles.length === 0) return;

      const file = acceptedFiles[0];

      if (!isValidFileType(file.name)) {
        setError('Invalid file type. Please upload CSV, Parquet, or Excel files.');
        return;
      }

      if (!isValidFileSize(file.size, maxSizeMB)) {
        setError(`File too large. Maximum size is ${maxSizeMB}MB.`);
        return;
      }

      onFileSelect(file);
    },
    [onFileSelect, maxSizeMB]
  );

  const { getRootProps, getInputProps, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/octet-stream': ['.parquet'],
    },
    maxFiles: 1,
    disabled: isUploading,
    onDragEnter: () => setDragActive(true),
    onDragLeave: () => setDragActive(false),
  });

  const isActive = isDragReject || error;

  return (
    <div className={cn('w-full', className)}>
      <div
        {...getRootProps()}
        className={cn(
          'relative border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer',
          dragActive && !isActive
            ? 'border-accent bg-accent/5'
            : isActive
            ? 'border-error bg-error/5'
            : 'border-border hover:border-[#30363D] hover:bg-[#1C2128]/30',
          isUploading && 'pointer-events-none opacity-50'
        )}
      >
        <input {...getInputProps()} />

        {isUploading ? (
          <div className="space-y-3">
            <div className="h-8 w-8 mx-auto">
              <svg className="animate-spin h-8 w-8 text-accent" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
            </div>
            <div>
              <p className="text-sm text-text-primary">Uploading...</p>
              <p className="text-xs text-text-secondary mt-1">{uploadProgress}%</p>
            </div>
            {/* Progress bar */}
            <div className="w-full h-1 bg-[#1C2128] rounded-full overflow-hidden">
              <div
                className="h-full bg-accent transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          </div>
        ) : error ? (
          <div className="space-y-2">
            <AlertTriangle className="h-8 w-8 text-error mx-auto" />
            <p className="text-sm text-error">{error}</p>
            <p className="text-xs text-text-secondary">Click or drag to try again</p>
          </div>
        ) : (
          <div className="space-y-2">
            <Upload className="h-8 w-8 text-text-secondary mx-auto" />
            <div>
              <p className="text-sm text-text-primary">
                <span className="font-medium">Click to upload</span> or drag and drop
              </p>
              <p className="text-xs text-text-secondary mt-1">
                CSV, Parquet, or Excel (max {maxSizeMB}MB)
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
