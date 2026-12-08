import api from './api';
import type { ChatRequest, ChatResponse } from '../types/chat';

export const chatService = {
    async ask(request: ChatRequest): Promise<ChatResponse> {
        const response = await api.post<ChatResponse>('/chat/ask', request);

        return response.data;
    }
};
