export function collectToolData(result, toolName) {
  return (result?.tool_results || [])
    .filter((item) => !toolName || item.tool === toolName)
    .map((item) => item.data)
    .filter(Boolean);
}

export function extractTransportOptions(result) {
  const toolData = collectToolData(result);

  const candidates = toolData.flatMap((item) => [
    item,
    ...(Array.isArray(item.options) ? item.options : []),
  ]);

  const options = candidates.flatMap((item) => [
    ...(Array.isArray(item.outbound_options) ? item.outbound_options : []),
    ...(Array.isArray(item.train_options) ? item.train_options : []),
    ...(Array.isArray(item.bus_options) ? item.bus_options : []),
    ...(Array.isArray(item.options) ? item.options : []),
  ]);

  const unique = new Map();

  options.forEach((option) => {
    const key =
      option.flight_number ||
      option.train_number ||
      option.service ||
      JSON.stringify([
        option.operator,
        option.departure_time,
        option.arrival_time,
        option.price,
      ]);

    if (!unique.has(key)) unique.set(key, option);
  });

  return [...unique.values()].slice(0, 8);
}

export function getAccommodationProperties(result) {
  return collectToolData(result, 'search_accommodation_options')
    .flatMap((data) =>
      Array.isArray(data.properties) ? data.properties : []
    );
}

export function getAttractions(result) {
  const records = collectToolData(result, 'find_nearby_attractions')
    .flatMap((data) =>
      Array.isArray(data.attractions) ? data.attractions : []
    );

  const seen = new Set();

  return records.filter((place) => {
    const name = String(place?.name || '').trim();

    if (
      !name ||
      /abandoned house|front gate|residency|travellers coimbatore/i.test(name)
    ) {
      return false;
    }

    const key = name.toLowerCase();
    if (seen.has(key)) return false;

    seen.add(key);
    return true;
  }).slice(0, 12);
}

export function getWeatherData(result) {
  const toolData = collectToolData(result);

  for (const item of toolData) {
    const text = JSON.stringify(item).toLowerCase();

    if (
      text.includes('forecast') ||
      text.includes('temperature') ||
      text.includes('weather')
    ) {
      return item;
    }
  }

  return null;
}
