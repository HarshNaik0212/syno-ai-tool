import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { sessionApi, datasetApi, operationApi, chatApi, modelApi, healthApi, uploadFile } from '@/api/endpoints';
import { useSessionStore } from '@/stores/sessionStore';
import type { ChatRequest, ExportRequest, PaginationParams } from '@/types';
import toast from 'react-hot-toast';

// Session hooks
export function useCreateSession() {
  const queryClient = useQueryClient();
  const setSession = useSessionStore((s) => s.setSession);
  const setLoading = useSessionStore((s) => s.setLoading);
  const setError = useSessionStore((s) => s.setError);

  return useMutation({
    mutationFn: sessionApi.create,
    onMutate: () => setLoading(true),
    onSuccess: (data) => {
      // Backend returns { session_id, created_at, message }
      const session = {
        id: data.session_id,
        active_dataset_id: null,
        created_at: data.created_at,
        updated_at: data.created_at,
        status: 'active' as const,
      };
      setSession(session);
      queryClient.invalidateQueries({ queryKey: ['session', data.session_id] });
    },
    onError: (error: Error) => {
      setError(error.message);
      toast.error('Failed to create session');
    },
    onSettled: () => setLoading(false),
  });
}

export function useSession(id: string | null) {
  return useQuery({
    queryKey: ['session', id],
    queryFn: () => (id ? sessionApi.get(id) : null),
    enabled: !!id,
    staleTime: 30_000,
    refetchInterval: 60_000,
  });
}

export function useSessions() {
  return useQuery({
    queryKey: ['sessions'],
    queryFn: sessionApi.list,
    staleTime: 10_000,
    refetchOnWindowFocus: false,
  });
}

// Dataset hooks
export function useDatasets(params?: PaginationParams) {
  const sessionId = typeof window !== 'undefined' ? localStorage.getItem('syno_session_id') : null;
  return useQuery({
    queryKey: ['datasets', params, sessionId],
    queryFn: () => datasetApi.list(params),
    enabled: !!sessionId,
    staleTime: 10_000,
    refetchOnWindowFocus: false,
  });
}

export function useAllDatasets() {
  return useQuery({
    queryKey: ['all-datasets'],
    queryFn: datasetApi.listAll,
    staleTime: 10_000,
    refetchOnWindowFocus: false,
  });
}

export function useDataset(id: string | null) {
  return useQuery({
    queryKey: ['dataset', id],
    queryFn: () => (id ? datasetApi.get(id) : null),
    enabled: !!id,
    staleTime: 10_000,
  });
}

export function useSetActiveDataset() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: datasetApi.setActive,
    onSuccess: (dataset) => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
      toast.success(`"${dataset.name}" is now active`);
    },
  });
}

export function useDeleteDataset() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: datasetApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
      toast.success('Dataset deleted');
    },
  });
}

export function useDataProfile(id: string | null) {
  return useQuery({
    queryKey: ['profile', id],
    queryFn: () => (id ? datasetApi.getProfile(id) : null),
    enabled: !!id,
    staleTime: 30_000,
  });
}

export function useDatasetData(id: string | null, limit = 100, offset = 0) {
  return useQuery({
    queryKey: ['dataset-data', id, limit, offset],
    queryFn: () => (id ? datasetApi.getData(id, limit, offset) : null),
    enabled: !!id,
    staleTime: 10_000,
    refetchOnWindowFocus: false,
  });
}

// Operation hooks
export function useOperations(params?: PaginationParams) {
  const sessionId = typeof window !== 'undefined' ? localStorage.getItem('syno_session_id') : null;
  return useQuery({
    queryKey: ['operations', sessionId, params],
    queryFn: () => operationApi.list(params),
    enabled: !!sessionId,
    staleTime: 2_000,
    refetchInterval: 3_000,
    refetchOnWindowFocus: false,
  });
}

export function useAllOperations() {
  return useQuery({
    queryKey: ['all-operations'],
    queryFn: operationApi.listAll,
    staleTime: 5_000,
    refetchOnWindowFocus: false,
  });
}

export function useUndo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: operationApi.undo,
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['operations'] });
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
      if (data.success) {
        toast.success(data.message);
      } else {
        toast.error('Nothing to undo');
      }
    },
  });
}

export function useExport() {
  return useMutation({
    mutationFn: operationApi.export,
    onSuccess: (data) => {
      toast.success('Export started. Download will begin shortly.');
      // Trigger download
      window.open(data.download_url, '_blank');
    },
  });
}

// Chat hooks
export function useSendChat() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: chatApi.send,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['operations'] });
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    },
  });
}

// Model hooks
export function useModels(params?: PaginationParams) {
  const sessionId = typeof window !== 'undefined' ? localStorage.getItem('syno_session_id') : null;
  return useQuery({
    queryKey: ['models', params, sessionId],
    queryFn: () => modelApi.list(params),
    enabled: !!sessionId,
    staleTime: 10_000,
  });
}

export function useDeleteModel() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: modelApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['models'] });
      toast.success('Model deleted');
    },
  });
}

// Health hook
export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: healthApi.check,
    staleTime: 30_000,
    refetchInterval: 60_000,
    retry: 3,
  });
}

// Upload hook
export function useUpload(onSuccess?: (data: unknown) => void) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ file, onProgress }: { file: File; onProgress?: (p: number) => void }) =>
      uploadFile(file, onProgress),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
      queryClient.invalidateQueries({ queryKey: ['operations'] });
      toast.success('File uploaded successfully');
      onSuccess?.(data);
    },
    onError: () => {
      toast.error('Upload failed');
    },
  });
}
