import { cn } from '../../lib/cn';

export interface SkeletonProps {
  variant?: 'text' | 'circle' | 'block';
  lines?: number;
  className?: string;
}

export function Skeleton({ variant = 'text', lines = 1, className }: SkeletonProps) {
  if (variant === 'circle') {
    return (
      <div
        role="status"
        aria-label="Loading"
        className={cn('h-10 w-10 animate-pulse rounded-full bg-surface-muted', className)}
      />
    );
  }

  if (variant === 'block') {
    return (
      <div
        role="status"
        aria-label="Loading"
        className={cn('h-24 w-full animate-pulse rounded-lg bg-surface-muted', className)}
      />
    );
  }

  return (
    <div role="status" aria-label="Loading" className="space-y-2">
      {Array.from({ length: lines }).map((_, idx) => (
        <div
          key={idx}
          className={cn(
            'h-3.5 animate-pulse rounded bg-surface-muted',
            idx === lines - 1 && lines > 1 ? 'w-3/4' : 'w-full',
            className
          )}
        />
      ))}
    </div>
  );
}
