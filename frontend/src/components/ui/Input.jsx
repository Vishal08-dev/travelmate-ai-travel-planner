import { forwardRef } from 'react';

export const Input = forwardRef(({ className = '', ...props }, ref) => (
  <input ref={ref} className={`input ${className}`} {...props} />
));

Input.displayName = 'Input';
