export type MessageRole = 'user' | 'assistant';
export type DeliveryStatus = 'pending' | 'sent' | 'failed';

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: string;
  deliveryStatus?: DeliveryStatus;
}

export type SendMessageFn = (
  prompt: string,
  signal: AbortSignal,
) => Promise<string>;
