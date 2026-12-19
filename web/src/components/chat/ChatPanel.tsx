import { useEffect, useRef, type FormEvent, type KeyboardEvent } from 'react';
import { MessageSquare, Send } from 'lucide-react';
import { useChat } from '../../hooks/useChat';
import type { SendMessageFn } from '../../types/chat';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { EmptyState } from '../ui/EmptyState';
import { Skeleton } from '../ui/Skeleton';
import { MessageBubble } from './MessageBubble';

interface ChatPanelProps {
  sendMessage: SendMessageFn;
}

function formatTime(isoString: string): string {
  return new Date(isoString).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function ChatPanel({ sendMessage }: ChatPanelProps) {
  const {
    messages,
    input,
    setInput,
    error,
    clearError,
    submitMessage,
    isSending,
    canSubmit,
  } = useChat({ sendMessage });

  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length, isSending]);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    void submitMessage();
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      void submitMessage();
    }
  };

  return (
    <section
      aria-label="Atlas Copilot Chat"
      className="flex h-[calc(100vh-8rem)] flex-col overflow-hidden rounded-xl border border-border bg-surface shadow-sm"
    >
      {/* Message History */}
      <div className="flex-1 space-y-4 overflow-y-auto bg-canvas/60 p-4">
        {messages.length === 0 ? (
          <div className="flex h-full items-center justify-center">
            <EmptyState
              icon={<MessageSquare className="h-5 w-5" />}
              title="Ask Atlas Copilot"
              description="Query ingested runbooks, support tickets, and system docs. Type 'fail' to test error rollback."
            />
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={
                msg.deliveryStatus === 'pending' ? 'opacity-65 transition-opacity' : ''
              }
            >
              <MessageBubble
                role={msg.role}
                content={msg.content}
                timestamp={formatTime(msg.timestamp)}
                footer={
                  msg.deliveryStatus === 'pending' ? (
                    <Badge tone="warning">Sending...</Badge>
                  ) : undefined
                }
              />
            </div>
          ))
        )}

        {isSending && (
          <div
            aria-label="Assistant is typing"
            className="flex items-center gap-3 rounded-lg border border-border bg-surface p-3"
          >
            <Skeleton variant="circle" />
            <div className="flex-1">
              <Skeleton lines={2} />
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Inline Error Banner */}
      {error && (
        <div
          role="alert"
          className="mx-4 mt-3 flex items-center justify-between rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          <span>{error}</span>
          <button
            type="button"
            onClick={clearError}
            className="ml-4 font-medium underline hover:text-red-900"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Controlled Input Form */}
      <form onSubmit={handleSubmit} className="border-t border-border bg-surface p-4">
        <div className="flex items-end gap-2.5">
          <label htmlFor="chat-input" className="sr-only">
            Message Atlas Copilot
          </label>
          <textarea
            id="chat-input"
            rows={2}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question... (Enter to send, Shift+Enter for new line)"
            className="flex-1 resize-none rounded-lg border border-border bg-canvas px-3 py-2 text-sm text-ink placeholder:text-ink-muted focus:border-brand focus:outline-none"
          />
          <Button
            type="submit"
            disabled={!canSubmit}
            isLoading={isSending}
          >
            <Send className="h-4 w-4" />
            {isSending ? 'Sending...' : 'Send'}
          </Button>
        </div>
      </form>
    </section>
  );
}

