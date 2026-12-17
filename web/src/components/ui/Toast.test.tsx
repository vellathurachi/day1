import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { ToastProvider } from './ToastProvider';
import { useToast } from './toastContext';

function ToastTrigger() {
  const { pushToast } = useToast();
  return (
    <button
      type="button"
      onClick={() => pushToast({ title: 'Saved', description: 'Changes applied', tone: 'success' })}
    >
      Notify
    </button>
  );
}

describe('ToastProvider', () => {
  it('displays and dismisses a toast notification', async () => {
    const user = userEvent.setup();

    render(
      <ToastProvider>
        <ToastTrigger />
      </ToastProvider>
    );

    await user.click(screen.getByRole('button', { name: /notify/i }));
    expect(screen.getByText('Saved')).toBeInTheDocument();
    expect(screen.getByText('Changes applied')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /dismiss notification/i }));
    expect(screen.queryByText('Saved')).not.toBeInTheDocument();
  });
});
