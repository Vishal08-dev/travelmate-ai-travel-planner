export function Chip({ className = '', variant = 'default', children }) {
  return (
    <span className={`chip chip-${variant} ${className}`}>
      {children}
    </span>
  );
}
