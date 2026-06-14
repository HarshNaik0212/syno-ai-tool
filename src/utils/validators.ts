import { z } from 'zod';

export const chatMessageSchema = z.object({
  message: z.string().min(1, 'Message cannot be empty').max(4000),
  dataset_id: z.string().optional(),
  operation_type: z.string().optional(),
});

export const exportSchema = z.object({
  dataset_id: z.string().min(1),
  format: z.enum(['csv', 'parquet', 'excel']),
});

export type ChatMessageInput = z.infer<typeof chatMessageSchema>;
export type ExportInput = z.infer<typeof exportSchema>;

export function validateChatMessage(message: string): string | null {
  const result = chatMessageSchema.safeParse({ message });
  if (!result.success) {
    return result.error.errors[0].message;
  }
  return null;
}

export function isValidFileSize(size: number, maxSizeMB: number = 500): boolean {
  return size <= maxSizeMB * 1024 * 1024;
}

export function isValidFileType(name: string): boolean {
  const validExtensions = ['.csv', '.parquet', '.xlsx', '.xls'];
  const ext = '.' + name.split('.').pop()?.toLowerCase();
  return validExtensions.includes(ext);
}

export function safeJsonParse<T>(str: string, fallback: T): T {
  try {
    return JSON.parse(str) as T;
  } catch {
    return fallback;
  }
}
