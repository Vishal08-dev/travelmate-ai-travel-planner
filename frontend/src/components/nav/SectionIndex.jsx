import { useState } from 'react';

const SECTIONS = [
  { id: 'transport', label: 'Transport', countKey: 'transport' },
  { id: 'accommodation', label: 'Stays', countKey: 'accommodation' },
  { id: 'research', label: 'Places to discover', countKey: 'research' },
  { id: 'budget', label: 'Budget', countKey: 'budget' },
  { id: 'itinerary', label: 'Day-by-day plan', countKey: 'itinerary' },
  { id: 'weather', label: 'Weather', countKey: 'weather' },
];

export function SectionIndex({ results, onSectionSelect }) {
  const [open, setOpen] = useState(false);

  const countFor = (key) => {
    const result = results?.[key];
    if (!result) return 0;
    if (key === 'transport') {
      const toolData = result.tool_results || [];
      return [
        ...(toolData.flatMap((t) => t.data?.outbound_options || []) || []),
        ...(toolData.flatMap((t) => t.data?.train_options || []) || []),
        ...(toolData.flatMap((t) => t.data?.bus_options || []) || []),
      ].length;
    }
    if (key === 'accommodation') {
      return (result.tool_results?.flatMap((t) => t.data?.properties || []) || []).length;
    }
    if (key === 'research') {
      return (result.tool_results?.flatMap((t) => t.data?.attractions || []) || []).length;
    }
    if (key === 'itinerary') {
      return result.days?.length || 0;
    }
    if (key === 'weather') {
      return 1;
    }
    if (key === 'budget') {
      return result.budget_analysis?.total_cost ? 1 : 0;
    }
    return 0;
  };

  const hasData = (key) => countFor(key) > 0;

  const sectionStatus = (key) => {
    if (!hasData(key)) return 'empty';
    return 'ready';
  };

  return (
    <div className="section-index" style={{ position: 'relative' }}>
      <button
        type="button"
        className="jump-button"
        aria-expanded={open}
        aria-controls="jump-menu"
        onClick={() => setOpen(!open)}
      >
        <span className="jump-icon" aria-hidden="true">▾</span>
        Jump to section
      </button>

      {open && (
        <div id="jump-menu" className="jump-menu" role="menu" aria-label="Jump to section">
          {SECTIONS.map((section) => {
            const count = countFor(section.countKey);
            const status = sectionStatus(section.countKey);

            return (
              <button
                key={section.id}
                type="button"
                className="jump-item"
                role="menuitem"
                onClick={() => {
                  setOpen(false);
                  onSectionSelect(section.id);
                }}
              >
                <span className="jump-item-label">{section.label}</span>
                <span className="jump-item-count">{count}</span>
                <span
                  className={`jump-item-status ${status}`}
                  aria-label={status}
                />
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
