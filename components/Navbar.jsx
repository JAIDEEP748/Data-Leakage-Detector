import React from 'react'
import { Link } from 'react-router-dom'

function Navbar() {
  return (
    <nav className="card" style={{ marginBottom: 0 }}>
      <div className="container" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2>AI Data Leakage Detection</h2>
        <div>
          <Link to="/" style={{ marginRight: 16 }}>Home</Link>
          <Link to="/result">Result</Link>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
