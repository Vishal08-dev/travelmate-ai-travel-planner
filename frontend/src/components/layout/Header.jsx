import { useState } from 'react';

export function Header({ backendStatus }) {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="topbar">
      <div className="topbar-inner">
        <a href="#" className="brand" aria-label="TravelMate home">
          <span className="brand-symbol" aria-hidden="true">
            <span className="symbol-dot" aria-hidden="true" />
          </span>
          <span className="brand-text">travelmate<span className="brand-period">.</span></span>
        </a>

        <nav className="top-nav" aria-label="Main navigation">
          <a href="#planner" className="nav-link">Plan a trip</a>
          <a href="#how-it-works" className="nav-link">How it works</a>
        </nav>

        <div className="connection-status">
          <button
            type="button"
            className="menu-button"
            aria-label="Main menu"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen(!menuOpen)}
          >
            <span className="menu-icon" aria-hidden="true">
              {menuOpen ? '✕' : '☰'}
            </span>
          </button>
          <span className={`connection-dot ${backendStatus}`} aria-hidden="true" />
          <span>
            {backendStatus === 'checking'
              ? 'Checking API'
              : backendStatus === 'online'
                ? 'API connected'
                : 'API offline'}
          </span>
        </div>
      </div>

      {menuOpen && (
        <div className="mobile-menu" onClick={() => setMenuOpen(false)}>
          <div className="mobile-menu-panel" onClick={(e) => e.stopPropagation()}>
            <a href="#planner" className="mobile-menu-link" onClick={() => setMenuOpen(false)}>
              Plan a trip
            </a>
            <a href="#how-it-works" className="mobile-menu-link" onClick={() => setMenuOpen(false)}>
              How it works
            </a>
          </div>
        </div>
      )}
    </header>
  );
}
