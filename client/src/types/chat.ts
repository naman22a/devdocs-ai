export interface ChatRequest {
    question: string;
    document_ids: string[];
}

export interface ChatSource {
    document_id: string;
    document_name: string;
    page_number: number | null;
    chunk_index: number | null;
    content: string;
}

export interface ChatResponse {
    answer: string;
    sources: ChatSource[];
}
