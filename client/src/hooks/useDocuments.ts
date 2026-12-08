import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { documentService } from '../services/documentService';

export const DOCUMENTS_QUERY_KEY = ['documents'];

export function useDocuments() {
    return useQuery({
        queryKey: DOCUMENTS_QUERY_KEY,
        queryFn: documentService.getAll
    });
}

export function useUploadDocument() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: documentService.upload,
        onSuccess: () => {
            queryClient.invalidateQueries({
                queryKey: DOCUMENTS_QUERY_KEY
            });
        }
    });
}

export function useDeleteDocument() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: documentService.delete,
        onSuccess: () => {
            queryClient.invalidateQueries({
                queryKey: DOCUMENTS_QUERY_KEY
            });
        }
    });
}
