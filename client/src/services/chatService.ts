import api from './api';
import type { ChatRequest, ChatResponse } from '../types/chat';

const chatService = {
    async askQuestion(payload: ChatRequest): Promise<ChatResponse> {
        const response = await api.post<ChatResponse>('/chat/ask', payload);
        return response.data;
    }
};

export default chatService;
