export function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <a href="#" className="brand-footer" aria-label="TravelMate home">
          <span className="brand-symbol" aria-hidden="true">
            <span className="symbol-dot" aria-hidden="true" />
          </span>
          <span className="brand-text">travelmate<span className="brand-period">.</span></span>
        </a>
        <div className="footer-copy">
          <p>Thoughtful journeys, made simpler.</p>
          <p>© {new Date().getFullYear()} TravelMate</p>
        </div>
      </div>
    </footer>
  );
}
