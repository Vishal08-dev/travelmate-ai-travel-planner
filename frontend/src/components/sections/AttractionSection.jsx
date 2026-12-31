import { getAttractions } from '../../lib/extract';
import { prettyLabel } from '../../lib/format';
import { mapsSearchUrl, mapsDirectionsUrl } from '../../lib/maps';
import { SectionHeading } from '../ui/SectionHeading';
import { Card } from '../ui/Card';
import { AttractionImage } from '../ui/AttractionImage';

export function AttractionSection({ result, trip }) {
  const attractions = getAttractions(result);

  return (
    <section id="places" className="result-section section-anchor">
      <div className="result-section-inner">
        <SectionHeading
          eyebrow={`Explore ${String(trip.destination).toUpperCase()}`}
          title="Places worth discovering"
          subtitle="Attractions and points of interest found around your destination."
          count={attractions.length}
        />

        {!attractions.length ? (
          <div className="empty-state">
            <p>No attraction listings were returned.</p>
          </div>
        ) : (
          <div className="place-list">
            {attractions.map((place) => {
              const hasCoordinates =
                place.latitude != null && place.longitude != null &&
                Number.isFinite(Number(place.latitude)) &&
                Number.isFinite(Number(place.longitude));

              const mapUrl = hasCoordinates
                ? `https://www.google.com/maps/search/?api=1&query=${place.latitude},${place.longitude}`
                : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${place.name}, ${trip.destination}`)}`;

              return (
                <Card key={`${place.type}-${place.id || place.name}`} className="attraction-card card--flush">
                  <div className="attraction-card-content">
                    <div className="attraction-media">
                      <AttractionImage place={place} />
                      <span className="attraction-type-tag">
                        {prettyLabel(place.category || 'Attraction')}
                      </span>
                    </div>

                    <div className="attraction-body">
                      <h4>{place.name}</h4>
                      <p className="attraction-description">
                        {place.description ||
                          `Explore this ${String(place.category || 'attraction').replaceAll('_', ' ')} in ${trip.destination}.`}
                      </p>

                      <div className="attraction-actions">
                        <a href={mapUrl} target="_blank" rel="noreferrer" className="action-link">
                          Open in Google Maps ↗
                        </a>
                        <a
                          href={`https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(trip.origin)}&destination=${encodeURIComponent(`${place.name}, ${trip.destination}`)}`}
                          target="_blank"
                          rel="noreferrer"
                          className="action-link"
                        >
                          Directions ↗
                        </a>
                      </div>

                      {place.website && (
                        <a
                          href={place.website}
                          target="_blank"
                          rel="noreferrer"
                          className="action-link website-link"
                        >
                          Official / reference page ↗
                        </a>
                      )}
                    </div>
                  </div>
                </Card>
              );
            })}
          </div>
        )}

        <a href="#top" className="back-to-top">
          Back to top ↑
        </a>
      </div>
    </section>
  );
}
