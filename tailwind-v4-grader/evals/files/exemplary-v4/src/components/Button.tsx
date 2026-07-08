import { cn } from '~/lib/utils';

interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  children: React.ReactNode;
  disabled?: boolean;
}

export function Button({ variant = 'primary', size = 'md', children, disabled }: ButtonProps) {
  return (
    <button
      disabled={disabled}
      className={cn(
        'inline-flex items-center justify-center font-medium transition-all',
        'focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-brand/50',
        'disabled:pointer-events-none disabled:opacity-50',
        {
          'rounded-button px-4 py-2 text-sm': size === 'md',
          'rounded-button px-3 py-1.5 text-xs': size === 'sm',
          'rounded-button px-6 py-3 text-base': size === 'lg',
          'bg-brand text-white hover:bg-brand-900': variant === 'primary',
          'bg-muted text-ink hover:bg-muted/80': variant === 'secondary',
          'bg-danger text-white hover:bg-danger/90': variant === 'danger',
        },
      )}
    >
      {children}
    </button>
  );
}
