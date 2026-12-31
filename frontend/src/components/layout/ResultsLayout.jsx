import { useCallback } from 'react';
import { TransportSection } from '../sections/TransportSection';
import { AccommodationSection } from '../sections/AccommodationSection';
import { BudgetSection } from '../sections/BudgetSection';
import { AttractionSection } from '../sections/AttractionSection';
import { ItinerarySection } from '../sections/ItinerarySection';
import { WeatherSection } from '../sections/WeatherSection';
import { SectionIndex } from '../nav/SectionIndex';
import { Card } from '../ui/Card';
import { money, formatDate } from '../../lib/format';

export function ResultsLayout({ tripResult, form, onPlanAgain }) {
  const trip = tripResult.trip_request || form;
  const results = tripResult.results || {};

  const scrollToSection = useCallback((sectionId) => {
    const el = document.getElementById(sectionId);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, []);

  return (
    <section id="results" className="results-page">
      <div className="results-page-inner">
        <div className="trip-header">
          <div className="trip-route">
            <span className="trip-origin">{trip.origin}</span>
            <span className="trip-arrow" aria-hidden="true">→</span>
            <span className="trip-destination">{trip.destination}</span>
          </div>
          <p className="trip-subtitle">Your travel options and suggested itinerary.</p>
        </div>

        <Card className="trip-summary-card">
          <div className="trip-summary-strip">
            <div className="summary-item">
              <small>Travellers</small>
              <strong>{trip.travellers}</strong>
            </div>
            <div className="summary-item">
              <small>Departure</small>
              <strong>{formatDate(trip.start_date)}</strong>
            </div>
            <div className="summary-item">
              <small>Duration</small>
              <strong>{trip.duration_days} days</strong>
            </div>
            <div className="summary-item">
              <small>Your budget</small>
              <strong>{money(trip.max_budget ?? null)}</strong>
            </div>
          </div>
        </Card>

        <SectionIndex results={results} onSectionSelect={scrollToSection} />

        <div className="results-sections">
          <TransportSection result={results.transport} trip={trip} />
          <AccommodationSection result={results.accommodation} trip={trip} />
          <BudgetSection result={results.budget} trip={trip} />
          <AttractionSection result={results.research} trip={trip} />
          <ItinerarySection result={results.itinerary || {}} />
          <WeatherSection result={results.research} destination={trip.destination} />
        </div>

        <div className="results-footer">
          <span>
            Provider prices, schedules and availability may require confirmation.
          </span>
          <button
            type="button"
            className="plan-again-button"
            onClick={onPlanAgain}
          >
            Plan another trip ↗
          </button>
        </div>
      </div>
    </section>
  );
}
