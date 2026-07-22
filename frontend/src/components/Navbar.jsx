import React from 'react'
import { Link } from 'react-router-dom'

function Navbar({ theme, onThemeChange, themes }) {
  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <div className="brand">
          <span className="brand-badge">AI</span>
          <div>
            <h1>Data Leakage Detector</h1>
            <p>Full-stack ML analysis for safer models</p>
          </div>
        </div>

        <div className="navbar-actions">
          <nav className="nav-links">
            <Link to="/">Home</Link>
            <Link to="/result">Result</Link>
            <Link to="/saved-files">Saved Files</Link>
          </nav>
          <button
            className="btn theme-toggle"
            onClick={() => onThemeChange()}
            aria-label="Toggle theme"
            title="Toggle theme"
          >
            <span className="moon-icon" />
          </button>
        </div>
      </div>
    </header>
  )
}

export default Navbar
