import { forwardRef } from 'react';

export const Select = forwardRef(({ className = '', ...props }, ref) => (
  <select ref={ref} className={`select ${className}`} {...props} />
));

Select.displayName = 'Select';
