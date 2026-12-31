import { useEffect, useMemo, useState } from 'react';
import { checkHealth, planTrip } from './lib/api';
import './App.css';
import { Header } from './components/layout/Header';
import { Footer } from './components/layout/Footer';
import { ResultsLayout } from './components/layout/ResultsLayout';
import { Button } from './components/ui/Button';
import { Input } from './components/ui/Input';
import { Select } from './components/ui/Select';

const INTEREST_OPTIONS = [
  'Nature', 'Sightseeing', 'Museums', 'Adventure', 'Beaches',
  'Food', 'Culture', 'Shopping', 'Wildlife',
];

const initialForm = {
  origin: 'Chennai',
  destination: 'Coimbatore',
  start_date: '',
  duration_days: 2,
  travellers: 3,
  max_budget: '',
  transport_preference: 'NO_PREFERENCE',
  accommodation_preference: 'NO_PREFERENCE',
  interests: ['Nature', 'Sightseeing'],
  special_requirements: '',
};

function App() {
  const [form, setForm] = useState(initialForm);
  const [backendStatus, setBackendStatus] = useState('checking');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [tripResult, setTripResult] = useState(null);

  const travellerCount = useMemo(
    () => Number(form.travellers || 0),
    [form.travellers]
  );

  useEffect(() => {
    checkHealth()
      .then((data) =>
        setBackendStatus(data.status === 'running' ? 'online' : 'offline')
      )
      .catch(() => setBackendStatus('offline'));
  }, []);

  function updateField(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  function toggleInterest(interest) {
    setForm((current) => ({
      ...current,
      interests: current.interests.includes(interest)
        ? current.interests.filter((item) => item !== interest)
        : [...current.interests, interest],
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setTripResult(null);

    if (!form.origin.trim() || !form.destination.trim()) {
      setError('Enter both your starting point and destination.');
      return;
    }

    if (!form.start_date) {
      setError('Choose your departure date.');
      return;
    }

    if (travellerCount < 1) {
      setError('Add at least one traveller.');
      return;
    }

    if (Number(form.duration_days) < 1) {
      setError('Trip duration must be at least one day.');
      return;
    }

    if (form.max_budget && Number(form.max_budget) <= 0) {
      setError('Budget must be greater than zero.');
      return;
    }

    const payload = {
      origin: form.origin.trim(),
      destination: form.destination.trim(),
      start_date: form.start_date,
      duration_days: Number(form.duration_days),
      travellers: travellerCount,
      max_budget: form.max_budget ? Number(form.max_budget) : null,
      currency: 'INR',
      transport_preference: form.transport_preference,
      accommodation_preference: form.accommodation_preference,
      interests: form.interests,
      special_requirements: form.special_requirements.trim() || null,
    };

    setLoading(true);

    try {
      const result = await planTrip(payload);
      setTripResult(result);
    } catch (requestError) {
      setError(
        requestError.message ||
          'Unable to generate your trip. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  }

  function handlePlanAgain() {
    setTripResult(null);
    setError('');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  const showResults = Boolean(tripResult);

  return (
    <div className="app-shell">
      <Header backendStatus={backendStatus} />

      <main id="top">
        {!showResults ? (
          <>
            <section className="hero-section">
              <div className="hero-copy">
                <div className="eyebrow">
                  <span className="eyebrow-line" aria-hidden="true" />
                  Your next journey starts here
                </div>
                <h1>Less planning.<br /><em>More discovering.</em></h1>
                <p className="hero-description">
                  Tell us where you want to go. TravelMate brings transport,
                  stays, local discoveries and a practical itinerary together
                  in one plan.
                </p>
                <div className="hero-points">
                  <span><i>01</i> One simple request</span>
                  <span><i>02</i> Travel research</span>
                  <span><i>03</i> One complete plan</span>
                </div>
              </div>
              <div className="hero-art" aria-label="Illustration of a travel destination">
                <div className="sun-disc" />
                <div className="art-mountain mountain-back" />
                <div className="art-mountain mountain-front" />
                <div className="art-water" />
                <div className="art-path" />
              </div>
            </section>

            <section className="planner-layout" id="planner">
              <div className="planner-intro">
                <div className="eyebrow">
                  <span className="eyebrow-line" aria-hidden="true" />
                  Start with the details
                </div>
                <h2>Build your trip</h2>
                <p>A few details help us create a plan around your journey.</p>
              </div>

              <form className="planner-form" onSubmit={handleSubmit}>
                <div className="form-section">
                  <div className="form-section-title">
                    <span>Journey</span>
                    <div>
                      <h3>Where are you heading?</h3>
                      <p>Tell us your starting point and destination.</p>
                    </div>
                  </div>

                  <div className="field-grid two-columns">
                    <label className="field">
                      <span>From</span>
                      <Input
                        name="origin"
                        value={form.origin}
                        onChange={updateField}
                        placeholder="e.g. Chennai"
                        required
                      />
                    </label>

                    <label className="field">
                      <span>Going to</span>
                      <Input
                        name="destination"
                        value={form.destination}
                        onChange={updateField}
                        placeholder="e.g. Coimbatore"
                        required
                      />
                    </label>
                  </div>

                  <div className="field-grid three-columns">
                    <label className="field">
                      <span>Departure date</span>
                      <Input
                        type="date"
                        name="start_date"
                        value={form.start_date}
                        onChange={updateField}
                        min={new Date().toISOString().split('T')[0]}
                        required
                      />
                    </label>

                    <label className="field">
                      <span>Duration</span>
                      <div className="input-suffix">
                        <Input
                          type="number"
                          name="duration_days"
                          min="1"
                          max="30"
                          value={form.duration_days}
                          onChange={updateField}
                          required
                        />
                        <span>days</span>
                      </div>
                    </label>

                    <label className="field">
                      <span>Total travellers</span>
                      <Input
                        type="number"
                        name="travellers"
                        min="1"
                        max="30"
                        value={form.travellers}
                        onChange={updateField}
                        required
                      />
                    </label>
                  </div>
                </div>

                <div className="form-divider" />

                <div className="form-section">
                  <div className="form-section-title">
                    <span>Preferences</span>
                    <div>
                      <h3>Shape the kind of trip you want.</h3>
                      <p>Choose your transport, stay and interests.</p>
                    </div>
                  </div>

                  <div className="field-grid two-columns">
                    <label className="field">
                      <span>Preferred transport</span>
                      <Select
                        name="transport_preference"
                        value={form.transport_preference}
                        onChange={updateField}
                      >
                        <option value="NO_PREFERENCE">No preference</option>
                        <option value="FLIGHT">Flight</option>
                        <option value="TRAIN">Train</option>
                        <option value="CAR">Car</option>
                        <option value="BUS">Bus</option>
                      </Select>
                    </label>

                    <label className="field">
                      <span>Stay preference</span>
                      <Select
                        name="accommodation_preference"
                        value={form.accommodation_preference}
                        onChange={updateField}
                      >
                        <option value="NO_PREFERENCE">No preference</option>
                        <option value="HOTEL">Hotel</option>
                        <option value="RESORT">Resort</option>
                        <option value="HOMESTAY">Homestay</option>
                        <option value="GUESTHOUSE">Guesthouse</option>
                        <option value="VILLA">Villa</option>
                      </Select>
                    </label>
                  </div>

                  <label className="field budget-field">
                    <span>Maximum budget <small>(optional, INR)</small></span>
                    <div className="currency-input">
                      <span>₹</span>
                      <Input
                        type="number"
                        name="max_budget"
                        min="1"
                        value={form.max_budget}
                        onChange={updateField}
                        placeholder="e.g. 30000"
                      />
                    </div>
                  </label>

                  <div className="field interest-field">
                    <span>What are you interested in?</span>
                    <div className="interest-options">
                      {INTEREST_OPTIONS.map((interest) => (
                        <button
                          type="button"
                          key={interest}
                          className={`interest-chip ${
                            form.interests.includes(interest) ? 'selected' : ''
                          }`}
                          onClick={() => toggleInterest(interest)}
                        >
                          {form.interests.includes(interest) && <b>✓</b>}
                          {interest}
                        </button>
                      ))}
                    </div>
                  </div>

                  <label className="field">
                    <span>Anything else we should know? <small>(optional)</small></span>
                    <textarea
                      name="special_requirements"
                      value={form.special_requirements}
                      onChange={updateField}
                      rows="3"
                      placeholder="Accessibility needs, pace of travel, food preferences..."
                    />
                  </label>
                </div>

                {error && (
                  <div className="error-banner" role="alert">
                    <span>!</span>
                    <p>{error}</p>
                  </div>
                )}

                <div className="submit-row">
                  <div className="submit-note">
                    <span className="secure-mark">✓</span>
                    <span>Your trip details are used to build this plan.</span>
                  </div>

                  <Button
                    type="submit"
                    variant="primary"
                    size="lg"
                    disabled={loading || backendStatus === 'offline'}
                  >
                    {loading ? (
                      <>
                        <span className="button-spinner" />
                        Building your trip…
                      </>
                    ) : (
                      <>Generate my trip<span> →</span></>
                    )}
                  </Button>
                </div>

                {backendStatus === 'offline' && (
                  <p className="backend-warning">
                    Start the FastAPI backend to generate a trip.
                  </p>
                )}
              </form>
            </section>

            <section className="how-section" id="how-it-works">
              <div className="eyebrow">
                <span className="eyebrow-line" aria-hidden="true" />
                Your trip, organised
              </div>
              <h2>From first idea to travel plan.</h2>
              <div className="workflow-steps">
                <div>
                  <span>01</span>
                  <h3>Share your plans</h3>
                  <p>Enter your destination, dates, budget and preferences.</p>
                </div>
                <div>
                  <span>02</span>
                  <h3>Explore options</h3>
                  <p>Review transport, accommodation and places to visit.</p>
                </div>
                <div>
                  <span>03</span>
                  <h3>Plan your days</h3>
                  <p>See a suggested itinerary and available cost information.</p>
                </div>
                <div>
                  <span>04</span>
                  <h3>Get going</h3>
                  <p>Open locations in Maps and confirm details with providers.</p>
                </div>
              </div>
            </section>
          </>
        ) : (
          <ResultsLayout
            tripResult={tripResult}
            form={form}
            onPlanAgain={handlePlanAgain}
          />
        )}
      </main>

      <Footer />
    </div>
  );
}

export default App;
