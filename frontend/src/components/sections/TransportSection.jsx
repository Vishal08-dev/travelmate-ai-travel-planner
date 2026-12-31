import { extractTransportOptions } from '../../lib/extract';
import { money, formatTime } from '../../lib/format';
import { prettyLabel } from '../../lib/format';
import { SectionHeading } from '../ui/SectionHeading';
import { Card } from '../ui/Card';

export function TransportSection({ result, trip }) {
  const options = extractTransportOptions(result);

  return (
    <section id="transport" className="result-section section-anchor">
      <div className="result-section-inner">
        <SectionHeading
          eyebrow="Getting there"
          title="Transport options"
          subtitle={`Available travel options from ${trip.origin} to ${trip.destination}.`}
          count={options.length}
        />

        {options.length ? (
          <div className="transport-list">
            {options.map((option, index) => (
              <Card key={option.flight_number || option.train_number || option.service || index}>
                <div className="transport-option">
                  <div className="transport-option-top">
                    <span className="transport-carrier">
                      {option.airline || option.operator || option.train_name || prettyLabel(trip.transport_preference)}
                    </span>
                    <strong className="transport-number">
                      {option.flight_number || option.train_number || option.service || `Option ${index + 1}`}
                    </strong>
                  </div>

                  <div className="transport-times">
                    <div className="transport-leg">
                      <small>Departure</small>
                      <b>{formatTime(option.departure_time || option.departure)}</b>
                      <span>{option.departure_airport || option.from || trip.origin}</span>
                    </div>
                    <span className="transport-arrow" aria-hidden="true">→</span>
                    <div className="transport-leg">
                      <small>Arrival</small>
                      <b>{formatTime(option.arrival_time || option.arrival)}</b>
                      <span>{option.arrival_airport || option.to || trip.destination}</span>
                    </div>
                  </div>

                  <div className="transport-option-bottom">
                    <span className="transport-duration">
                      {option.duration_minutes ? `${option.duration_minutes} minutes` : option.duration || 'Duration not provided'}
                      {option.stops !== undefined ? ` · ${option.stops === 0 ? 'Non-stop' : `${option.stops} stop(s)`}` : ''}
                    </span>
                    <strong className="transport-price">{money(option.price)}</strong>
                  </div>

                  {option.currency && option.currency !== 'INR' && (
                    <p className="provider-note">Quoted currency: {option.currency}</p>
                  )}
                </div>
              </Card>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>No transport options were returned by the provider for this request.</p>
          </div>
        )}

        <p className="disclaimer">
          Provider prices and schedules may change. Confirm availability and whether
          the displayed fare is per traveller or for the group before booking.
        </p>

        <a href="#top" className="back-to-top">
          Back to top ↑
        </a>
      </div>
    </section>
  );
}
