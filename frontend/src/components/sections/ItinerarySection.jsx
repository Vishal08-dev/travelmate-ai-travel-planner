import { formatDate, formatTime } from '../../lib/format';
import { mapsSearchUrl } from '../../lib/maps';
import { SectionHeading } from '../ui/SectionHeading';
import { Card } from '../ui/Card';

export function ItinerarySection({ result }) {
  const days = Array.isArray(result?.days) ? result.days : [];

  return (
    <section id="itinerary" className="result-section section-anchor">
      <div className="result-section-inner">
        <SectionHeading
          eyebrow="Your day-by-day plan"
          title="Trip itinerary"
          subtitle="Suggested activities organised across your trip."
        />

        {!days.length ? (
          <div className="empty-state">
            <p>No itinerary was returned for this trip.</p>
          </div>
        ) : (
          <div className="itinerary-days">
            {days.map((day, dayIndex) => (
              <Card key={`${day.day_number || dayIndex}`} className="itinerary-day-card">
                <div className="itinerary-day">
                  <div className="itinerary-day-heading">
                    <span>Day {day.day_number || dayIndex + 1}</span>
                    <strong>{formatDate(day.date)}</strong>
                  </div>

                  <div className="itinerary-activities">
                    {(day.activities || []).map((activity, index) => (
                      <div key={`${activity.title}-${index}`} className="itinerary-activity">
                        <div className="itinerary-time">
                          {formatTime(activity.start_time)}
                          {activity.end_time && (
                            <span>{formatTime(activity.end_time)}</span>
                          )}
                        </div>

                        <div className="itinerary-activity-copy">
                          <h4>{activity.title || 'Activity'}</h4>
                          {activity.description && <p>{activity.description}</p>}
                          {activity.location && (
                            <a
                              href={mapsSearchUrl(activity.location, result.destination)}
                              target="_blank"
                              rel="noreferrer"
                              className="action-link"
                            >
                              {activity.location} · Open in Maps ↗
                            </a>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}

        {result?.summary && (
          <div className="itinerary-summary">
            <p>{result.summary}</p>
          </div>
        )}

        <p className="disclaimer">
          Itinerary times are suggested planning times, not confirmed attraction
          opening hours or reservations.
        </p>

        <a href="#top" className="back-to-top">
          Back to top ↑
        </a>
      </div>
    </section>
  );
}
