import { useMutation } from '@tanstack/react-query';
import chatService from '../services/chatService';

export function useAskQuestion() {
    return useMutation({
        mutationFn: chatService.askQuestion
    });
}
