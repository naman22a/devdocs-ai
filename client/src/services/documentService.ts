import api from './api';
import type { Document } from '../types/document';

export const documentService = {
    async getAll(): Promise<Document[]> {
        const response = await api.get<Document[]>('/documents');
        return response.data;
    },

    async getById(id: string): Promise<Document> {
        const response = await api.get<Document>(`/documents/${id}`);
        return response.data;
    },

    async upload(file: File): Promise<Document> {
        const formData = new FormData();
        formData.append('file', file);

        const response = await api.post<Document>('/documents', formData);

        return response.data;
    },

    async delete(id: string): Promise<void> {
        await api.delete(`/documents/${id}`);
    }
};
