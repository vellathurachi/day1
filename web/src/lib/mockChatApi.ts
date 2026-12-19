import type { SendMessageFn } from '../types/chat';

export const mockSendMessage: SendMessageFn = (prompt, signal) => {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      if (prompt.toLowerCase().includes('fail')) {
        reject(new Error('Simulated network error: could not reach Atlas API.'));
        return;
      }
      resolve(
        `Atlas Copilot (Mock): Received "${prompt}". Ready to connect to the backend on Day 8.`,
      );
    }, 600);

    signal.addEventListener('abort', () => {
      clearTimeout(timer);
      reject(new DOMException('Aborted', 'AbortError'));
    });
  });
};
