export function SectionHeading({ eyebrow, title, subtitle, count }) {
  return (
    <div className="section-heading">
      <div className="section-heading-head">
        {eyebrow && <span className="section-eyebrow">{eyebrow}</span>}
        <h3 className="section-heading-title">{title}</h3>
      </div>
      {subtitle && <p className="section-subtitle">{subtitle}</p>}
      {count !== undefined && (
        <span className="section-count">
          {count} {count === 1 ? 'option' : 'options'}
        </span>
      )}
    </div>
  );
}
