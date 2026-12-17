import type { ComponentPropsWithoutRef } from 'react';
import { cn } from '../../lib/cn';

export interface CardProps extends ComponentPropsWithoutRef<'div'> {
  interactive?: boolean;
}

export function Card({ interactive = false, className, children, ...rest }: CardProps) {
  return (
    <div
      className={cn(
        'rounded-lg border border-border bg-surface text-ink shadow-xs',
        interactive && 'transition-shadow hover:shadow-md',
        className
      )}
      {...rest}
    >
      {children}
    </div>
  );
}

export function CardHeader({ className, children, ...rest }: ComponentPropsWithoutRef<'div'>) {
  return (
    <div className={cn('border-b border-border px-4 py-3', className)} {...rest}>
      {children}
    </div>
  );
}

export function CardBody({ className, children, ...rest }: ComponentPropsWithoutRef<'div'>) {
  return (
    <div className={cn('p-4', className)} {...rest}>
      {children}
    </div>
  );
}

export function CardFooter({ className, children, ...rest }: ComponentPropsWithoutRef<'div'>) {
  return (
    <div
      className={cn('border-t border-border bg-surface-muted/50 px-4 py-2.5', className)}
      {...rest}
    >
      {children}
    </div>
  );
}
