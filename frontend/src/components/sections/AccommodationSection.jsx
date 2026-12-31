import { getAccommodationProperties } from '../../lib/extract';
import { money, prettyLabel } from '../../lib/format';
import { mapsSearchUrl, mapsDirectionsUrl } from '../../lib/maps';
import { SectionHeading } from '../ui/SectionHeading';
import { Card } from '../ui/Card';
import { PlaceImage } from '../ui/PlaceImage';

export function AccommodationSection({ result, trip }) {
  const properties = getAccommodationProperties(result);

  return (
    <section id="stays" className="result-section section-anchor">
      <div className="result-section-inner">
        <SectionHeading
          eyebrow="Stays at your destination"
          title="Accommodation options"
          subtitle="Listings and prices returned by the accommodation provider."
          count={properties.length}
        />

        {!properties.length ? (
          <div className="empty-state">
            <p>No accommodation listings were returned.</p>
          </div>
        ) : (
          <div className="place-list">
            {properties.slice(0, 8).map((hotel, index) => {
              const image =
                hotel.images?.find((item) => item.original_image)?.original_image ||
                hotel.images?.find((item) => item.thumbnail)?.thumbnail;

              const location = hotel.location;
              const placeQuery = `${hotel.name}, ${trip.destination}`;

              const mapUrl =
                location?.latitude != null && location?.longitude != null
                  ? `https://www.google.com/maps/search/?api=1&query=${location.latitude},${location.longitude}`
                  : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(placeQuery)}`;

              return (
                <Card key={`${hotel.name}-${index}`} className="hotel-card card--flush">
                  <div className="hotel-card-content">
                    <div className="hotel-media">
                      <PlaceImage src={image} name={hotel.name} category={hotel.type || 'Accommodation'} />
                      <span className="hotel-type-tag">
                        {prettyLabel(hotel.type || 'Stay')}
                      </span>
                    </div>

                    <div className="hotel-body">
                      <div className="hotel-header">
                        <h4>{hotel.name}</h4>
                        {hotel.rating != null && (
                          <span className="hotel-rating">
                            ★ {Number(hotel.rating).toFixed(1)}
                          </span>
                        )}
                      </div>

                      <p className="hotel-description">
                        {hotel.description || 'Accommodation listing from the travel search provider.'}
                      </p>

                      <div className="hotel-price">
                        {hotel.display_total_price ||
                          hotel.display_price_per_night ||
                          money(hotel.total_price ?? hotel.price_per_night)}
                        <small>
                          {hotel.display_total_price || hotel.total_price
                            ? ' total quoted stay'
                            : hotel.display_price_per_night || hotel.price_per_night
                              ? ' per night'
                              : ''}
                        </small>
                      </div>

                      {!!hotel.amenities?.length && (
                        <div className="amenity-list">
                          {hotel.amenities.slice(0, 4).map((amenity) => (
                            <span key={amenity} className="amenity-chip">
                              {amenity}
                            </span>
                          ))}
                        </div>
                      )}

                      <div className="hotel-actions">
                        <a href={mapUrl} target="_blank" rel="noreferrer" className="action-link">
                          Open in Google Maps ↗
                        </a>
                        <a
                          href={`https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(trip.origin)}&destination=${encodeURIComponent(placeQuery)}`}
                          target="_blank"
                          rel="noreferrer"
                          className="action-link"
                        >
                          Directions ↗
                        </a>
                      </div>

                      {hotel.source && (
                        <p className="provider-note">Source: {hotel.source}</p>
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
