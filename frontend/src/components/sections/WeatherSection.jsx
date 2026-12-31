import { formatDate } from '../../lib/format';
import { SectionHeading } from '../ui/SectionHeading';
import { Card } from '../ui/Card';

export function WeatherSection({ result, destination }) {
  const toolData = result?.tool_results || [];

  let weather = null;
  for (const item of toolData) {
    const text = JSON.stringify(item).toLowerCase();
    if (
      text.includes('forecast') ||
      text.includes('temperature') ||
      text.includes('weather')
    ) {
      weather = item;
      break;
    }
  }

  if (!weather) return null;

  const forecast = weather.forecast || weather.daily || weather.weather || weather;
  const entries = Array.isArray(forecast) ? forecast : [];

  return (
    <section id="weather" className="result-section section-anchor">
      <div className="result-section-inner">
        <SectionHeading
          eyebrow="Local conditions"
          title={`Weather in ${destination}`}
          subtitle="Weather information returned by the destination research provider."
        />

        {entries.length > 0 ? (
          <div className="weather-list">
            {entries.slice(0, 7).map((item, index) => (
              <Card key={index} className="weather-card-item">
                <div className="weather-entry">
                  <strong>{formatDate(item.date || item.datetime)}</strong>
                  <span>{item.description || item.condition || item.summary || 'Forecast'}</span>
                  {(item.temperature != null || item.temp != null) && (
                    <b>{item.temperature ?? item.temp}°</b>
                  )}
                </div>
              </Card>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>
              {weather.summary || weather.description || weather.condition ||
                'Weather information was returned, but a daily forecast is unavailable.'}
            </p>
          </div>
        )}

        <p className="disclaimer">
          Forecast information can change. Check the latest local forecast before travelling.
        </p>

        <a href="#top" className="back-to-top">
          Back to top ↑
        </a>
      </div>
    </section>
  );
}
