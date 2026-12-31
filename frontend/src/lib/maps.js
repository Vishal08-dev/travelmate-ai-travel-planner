export function mapsSearchUrl(name, destination) {
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
    `${name}, ${destination || ''}`
  )}`;
}

export function mapsDirectionsUrl(origin, destination) {
  return `https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(
    origin || ''
  )}&destination=${encodeURIComponent(destination || '')}`;
}
