import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { MessageBubble } from './MessageBubble';

describe('MessageBubble', () => {
  it('renders content, timestamp, and optional footer slot', () => {
    render(
      <MessageBubble
        role="assistant"
        content="Here is your answer."
        timestamp="10:45 AM"
        footer={<span>Source: runbook.md</span>}
      />
    );

    expect(screen.getByRole('article', { name: /assistant message/i })).toBeInTheDocument();
    expect(screen.getByText('Here is your answer.')).toBeInTheDocument();
    expect(screen.getByText('10:45 AM')).toBeInTheDocument();
    expect(screen.getByText('Source: runbook.md')).toBeInTheDocument();
  });
});
