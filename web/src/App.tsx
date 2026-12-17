import { useState } from 'react';
import { Bot, FileText, FolderOpen, MessageSquare, Sparkles, Ticket } from 'lucide-react';
import { AppShell } from './components/layout/AppShell';
import { MessageBubble } from './components/chat/MessageBubble';
import { Badge } from './components/ui/Badge';
import { Button } from './components/ui/Button';
import { Card, CardBody, CardFooter, CardHeader } from './components/ui/Card';
import { EmptyState } from './components/ui/EmptyState';
import { Modal } from './components/ui/Modal';
import { Skeleton } from './components/ui/Skeleton';
import { useToast } from './components/ui/toastContext';

export default function App() {
  const [modalOpen, setModalOpen] = useState(false);
  const [isLoadingDemo, setIsLoadingDemo] = useState(false);
  const { pushToast } = useToast();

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
        Day 6 &bull; Typed UI Foundation
      </div>
    </div>
  );

  const topbar = (
    <>
      <div className="flex items-center gap-2.5">
        <h1 className="text-sm font-semibold">Component Library &amp; Layout Shell</h1>
        <Badge tone="brand">M2 &bull; Day 6</Badge>
      </div>
      <div className="flex items-center gap-2">
        <Button
          variant="secondary"
          size="sm"
          onClick={() =>
            pushToast({
              title: 'Corpus index synced',
              description: '42 documents ready for Day 7 retrieval.',
              tone: 'success',
            })
          }
        >
          Trigger Toast
        </Button>
        <Button size="sm" onClick={() => setModalOpen(true)}>
          Open Modal
        </Button>
      </div>
    </>
  );

  return (
    <AppShell sidebar={sidebar} topbar={topbar}>
      <div className="mx-auto max-w-4xl space-y-6">
        {/* Conversation Preview */}
        <Card>
          <CardHeader className="flex items-center justify-between">
            <span className="text-sm font-semibold">MessageBubble Composition</span>
            <Badge tone="success">Citation Slot Ready</Badge>
          </CardHeader>
          <CardBody className="space-y-4 bg-canvas/60">
            <MessageBubble
              role="user"
              content="Why did the nightly ingestion job skip 3 CSV records?"
              timestamp="10:41 AM"
            />
            <MessageBubble
              role="assistant"
              content="Three rows in tickets_export.csv failed Pydantic validation due to missing priority values and were logged to the quarantine report."
              timestamp="10:41 AM"
              footer={
                <>
                  <Badge tone="brand">CSV • tickets_export.csv</Badge>
                  <Badge tone="neutral">MD • ingestion-guide.md</Badge>
                </>
              }
            />
          </CardBody>
        </Card>

        {/* Controls & Badges */}
        <Card>
          <CardHeader>
            <span className="text-sm font-semibold">Buttons &amp; Semantic Badges</span>
          </CardHeader>
          <CardBody className="space-y-4">
            <div className="flex flex-wrap items-center gap-2.5">
              <Button variant="primary">Primary</Button>
              <Button variant="secondary">Secondary</Button>
              <Button variant="ghost">Ghost</Button>
              <Button variant="danger">Danger</Button>
              <Button
                variant="secondary"
                isLoading={isLoadingDemo}
                onClick={() => {
                  setIsLoadingDemo(true);
                  window.setTimeout(() => setIsLoadingDemo(false), 1200);
                }}
              >
                {isLoadingDemo ? 'Running...' : 'Test Loading'}
              </Button>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="neutral">Neutral</Badge>
              <Badge tone="brand">Brand</Badge>
              <Badge tone="success">Resolved</Badge>
              <Badge tone="warning">Pending</Badge>
              <Badge tone="danger">Failed</Badge>
            </div>
          </CardBody>
          <CardFooter className="text-xs text-ink-muted">
            All variants consume semantic @theme tokens from tokens.css.
          </CardFooter>
        </Card>

        {/* Loading & Empty States */}
        <div className="grid gap-6 md:grid-cols-2">
          <Card>
            <CardHeader>
              <span className="text-sm font-semibold">Skeleton Loading State</span>
            </CardHeader>
            <CardBody className="space-y-4">
              <div className="flex items-center gap-3">
                <Skeleton variant="circle" />
                <div className="flex-1">
                  <Skeleton lines={2} />
                </div>
              </div>
              <Skeleton variant="block" />
            </CardBody>
          </Card>

          <EmptyState
            icon={<FolderOpen className="h-5 w-5" />}
            title="No active threads yet"
            description="Start a new troubleshooting session or run ingestion to populate your corpus."
            action={
              <Button
                size="sm"
                onClick={() =>
                  pushToast({
                    title: 'Ready for Day 7',
                    description: 'Connect this action to POST /api/chat tomorrow.',
                    tone: 'neutral',
                  })
                }
              >
                <Sparkles className="h-4 w-4" />
                New Thread
              </Button>
            }
          />
        </div>
      </div>

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Confirm Corpus Re-index"
        footer={
          <>
            <Button variant="secondary" size="sm" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button
              size="sm"
              onClick={() => {
                setModalOpen(false);
                pushToast({
                  title: 'Action confirmed',
                  description: 'Modal closed cleanly via button or Escape key.',
                  tone: 'success',
                });
              }}
            >
              Confirm
            </Button>
          </>
        }
      >
        <p className="text-ink-muted">
          Press <kbd className="rounded border border-border bg-surface-muted px-1.5 py-0.5 text-xs">Esc</kbd>, click the backdrop, or use the buttons below to test accessible modal dismissal.
        </p>
      </Modal>
    </AppShell>
  );
}
