import { Bot, FileText, MessageSquare, RotateCcw, Ticket } from 'lucide-react';
import { useState } from 'react';
import { ChatPanel } from './components/chat/ChatPanel';
import { AppShell } from './components/layout/AppShell';
import { Badge } from './components/ui/Badge';
import { Button } from './components/ui/Button';
import { useToast } from './components/ui/toastContext';
import { mockSendMessage } from './lib/mockChatApi';

export default function App() {
  const [chatSessionKey, setChatSessionKey] = useState(0);
  const { pushToast } = useToast();

  const handleNewThread = () => {
    setChatSessionKey((prev) => prev + 1);
    pushToast({
      title: 'New thread started',
      description: 'Local chat state has been reset.',
      tone: 'neutral',
    });
  };

  const sidebar = (
    <div className="flex h-full flex-col justify-between p-4">
      <div className="space-y-6">
        <div className="flex items-center gap-2.5 px-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand text-white">
            <Bot className="h-5 w-5" />
          </div>
          <div>
            <p className="text-sm font-semibold leading-none">Atlas Copilot</p>
            <p className="mt-1 text-xs text-ink-muted">Support &amp; Ops</p>
          </div>
        </div>

        <nav className="space-y-1" aria-label="Primary">
          <button
            type="button"
            className="flex w-full items-center gap-2.5 rounded-md bg-brand-subtle px-3 py-2 text-sm font-medium text-brand"
          >
            <MessageSquare className="h-4 w-4" />
            Copilot Chat
          </button>
          <button
            type="button"
            className="flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium text-ink-muted hover:bg-surface-muted hover:text-ink"
          >
            <Ticket className="h-4 w-4" />
            Tickets
          </button>
          <button
            type="button"
            className="flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium text-ink-muted hover:bg-surface-muted hover:text-ink"
          >
            <FileText className="h-4 w-4" />
            Corpus
          </button>
        </nav>
      </div>

      <div className="rounded-lg border border-border bg-surface-muted/60 p-3 text-xs text-ink-muted">
        Day 7 &bull; Interactive Chat &amp; useChat Hook
      </div>
    </div>
  );

  const topbar = (
    <>
      <div className="flex items-center gap-2.5">
        <h1 className="text-sm font-semibold">Copilot Chat</h1>
        <Badge tone="brand">M2 &bull; Day 7</Badge>
      </div>
      <div className="flex items-center gap-2">
        <Button variant="secondary" size="sm" onClick={handleNewThread}>
          <RotateCcw className="h-3.5 w-3.5" />
          New Thread
        </Button>
      </div>
    </>
  );

  return (
    <AppShell sidebar={sidebar} topbar={topbar}>
      <div className="mx-auto max-w-4xl">
        <ChatPanel key={chatSessionKey} sendMessage={mockSendMessage} />
      </div>
    </AppShell>
  );
}

