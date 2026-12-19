import { useCallback, useEffect, useRef, useState } from 'react';
import type { ChatMessage, SendMessageFn } from '../types/chat';

export type ChatStatus = 'idle' | 'sending' | 'error';

interface UseChatOptions {
  sendMessage: SendMessageFn;
  initialMessages?: ChatMessage[];
}

export function useChat({ sendMessage, initialMessages = [] }: UseChatOptions) {
  const [messages, setMessages] = useState<ChatMessage[]>(initialMessages);
  const [input, setInput] = useState('');
  const [status, setStatus] = useState<ChatStatus>('idle');
  const [error, setError] = useState<string | null>(null);

  const abortControllerRef = useRef<AbortController | null>(null);

  useEffect(() => {
    return () => {
      abortControllerRef.current?.abort();
    };
  }, []);

  const submitMessage = useCallback(async () => {
    const trimmed = input.trim();
    if (!trimmed || status === 'sending') return;

    const optimisticId = crypto.randomUUID();
    const userMessage: ChatMessage = {
      id: optimisticId,
      role: 'user',
      content: trimmed,
      timestamp: new Date().toISOString(),
      deliveryStatus: 'pending',
    };

    // 1. Optimistically add user message & clear input
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setStatus('sending');
    setError(null);

    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const replyContent = await sendMessage(trimmed, controller.signal);

      if (controller.signal.aborted) return;

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: replyContent,
        timestamp: new Date().toISOString(),
        deliveryStatus: 'sent',
      };

      setMessages((prev) =>
        prev
          .map((msg) =>
            msg.id === optimisticId
              ? { ...msg, deliveryStatus: 'sent' as const }
              : msg,
          )
          .concat(assistantMessage),
      );
      setStatus('idle');
    } catch (err) {
      if (controller.signal.aborted) return;

      // 2. Roll back optimistic message & restore user draft
      setMessages((prev) => prev.filter((msg) => msg.id !== optimisticId));
      setInput(trimmed);
      setStatus('error');
      setError(
        err instanceof Error ? err.message : 'Failed to send message. Try again.',
      );
    } finally {
      if (abortControllerRef.current === controller) {
        abortControllerRef.current = null;
      }
    }
  }, [input, sendMessage, status]);

  const clearError = useCallback(() => {
    setError(null);
    if (status === 'error') setStatus('idle');
  }, [status]);

  return {
    messages,
    input,
    setInput,
    status,
    error,
    clearError,
    submitMessage,
    isSending: status === 'sending',
    canSubmit: input.trim().length > 0 && status !== 'sending',
  };
}
