export type DocumentStatus = 'processing' | 'completed' | 'failed';

export interface Document {
    id: string;
    filename: string;
    content_type: string | null;
    file_size: number;
    status: DocumentStatus;
    error_message: string | null;
    created_at: string;
}
