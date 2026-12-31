import { useEffect, useState } from 'react';
import { PlaceImage } from './PlaceImage';

export function AttractionImage({ place, className = '' }) {
  const [imageUrl, setImageUrl] = useState('');
  const [settled, setSettled] = useState(false);

  useEffect(() => {
    let cancelled = false;

    const title = place.wikipedia?.includes(':')
      ? place.wikipedia.split(':').slice(1).join(':').replaceAll('_', ' ')
      : place.name;

    const endpoint =
      `https://en.wikipedia.org/w/api.php?action=query&generator=search` +
      `&gsrsearch=${encodeURIComponent(title)}&gsrnamespace=0&gsrlimit=1` +
      `&prop=pageimages&piprop=thumbnail&pithumbsize=720&format=json&origin=*`;

    fetch(endpoint)
      .then((response) => (response.ok ? response.json() : null))
      .then((data) => {
        const page = data?.query?.pages
          ? Object.values(data.query.pages)[0]
          : null;

        if (!cancelled && page?.thumbnail?.source) {
          setImageUrl(page.thumbnail.source);
        }
      })
      .catch(() => {})
      .finally(() => {
        if (!cancelled) setSettled(true);
      });

    return () => {
      cancelled = true;
    };
  }, [place.name, place.wikipedia]);

  if (!settled) {
    return (
      <div className={`place-image-loading ${className}`}>
        Finding a place photo…
      </div>
    );
  }

  return (
    <PlaceImage
      src={imageUrl}
      name={place.name}
      category={place.category}
      className={className}
    />
  );
}
