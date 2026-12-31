import { forwardRef } from 'react';

export const Button = forwardRef(
  ({ className = '', variant = 'primary', size = 'md', children, disabled, ...props }, ref) => (
    <button
      ref={ref}
      className={`btn btn-${variant} btn-${size} ${className}`}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  )
);

Button.displayName = 'Button';
