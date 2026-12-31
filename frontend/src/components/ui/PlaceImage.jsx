import { useState } from 'react';
import { prettyLabel } from '../../lib/format';

export function PlaceImage({ src, name, category, className = '' }) {
  const [failed, setFailed] = useState(false);

  if (!src || failed) {
    return (
      <div className={`place-image-fallback ${className}`}>
        <span className="place-image-tag">{prettyLabel(category || 'Place')}</span>
        <strong className="place-image-name">{name}</strong>
      </div>
    );
  }

  return (
    <img
      className={`place-image ${className}`}
      src={src}
      alt={name}
      loading="lazy"
      onError={() => setFailed(true)}
    />
  );
}
