import type { ReactNode } from 'react';
import { cn } from '../../lib/cn';

export type MessageRole = 'user' | 'assistant' | 'system';

export interface MessageBubbleProps {
  role: MessageRole;
  content: string;
  timestamp?: string;
  isStreaming?: boolean;
  footer?: ReactNode;
}

export function MessageBubble({
  role,
  content,
  timestamp,
  isStreaming = false,
  footer,
}: MessageBubbleProps) {
  const isUser = role === 'user';

  return (
    <article
      aria-label={`${role} message`}
      className={cn('flex w-full flex-col gap-1', isUser ? 'items-end' : 'items-start')}
    >
      <div
        className={cn(
          'max-w-[80%] rounded-xl px-4 py-3 text-sm leading-relaxed',
          isUser
            ? 'bg-brand text-white'
            : 'border border-border bg-surface text-ink shadow-xs'
        )}
      >
        <p className="whitespace-pre-wrap">
          {content}
          {isStreaming && (
            <span
              aria-hidden="true"
              className="ml-1 inline-block h-4 w-1.5 animate-pulse bg-current align-middle"
            />
          )}
        </p>

        {footer && (
          <div className="mt-2.5 flex flex-wrap gap-1.5 border-t border-border/60 pt-2">
            {footer}
          </div>
        )}
      </div>

      {timestamp && <time className="px-1 text-xs text-ink-muted">{timestamp}</time>}
    </article>
  );
}
