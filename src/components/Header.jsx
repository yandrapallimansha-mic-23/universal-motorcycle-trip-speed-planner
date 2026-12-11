import { useState } from 'react'
import { FaBars, FaMotorcycle, FaXmark } from 'react-icons/fa6'

function Header({ activeView, apiStatus, onPlan, onValidation }) {
  const [menuOpen, setMenuOpen] = useState(false)
  const statusLabel = { checking: 'CONNECTING', online: 'API CONNECTED', offline: 'API OFFLINE' }[apiStatus]

  function openValidation(event) {
    event.preventDefault()
    setMenuOpen(false)
    onValidation()
  }

  return (
    <header className="site-header" id="top">
      <div className="header-inner page-wrap">
        <a className="brand" href="#top" aria-label="Universal Trip Planner home" onClick={() => { setMenuOpen(false); onPlan() }}>
          <span className="brand-mark"><FaMotorcycle aria-hidden="true" /></span>
          <span className="brand-name">UNIVERSAL<br /><b>TRIP PLANNER</b></span>
        </a>
        <button className="menu-toggle" type="button" aria-label={menuOpen ? 'Close navigation' : 'Open navigation'} aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? <FaXmark aria-hidden="true" /> : <FaBars aria-hidden="true" />}
        </button>
        <nav className={`main-nav ${menuOpen ? 'nav-open' : ''}`} aria-label="Main navigation">
          <a className={activeView === 'plan' ? 'nav-active' : ''} href="#trip-form" onClick={() => { setMenuOpen(false); onPlan() }}>Plan a trip</a>
          <a className={activeView === 'validation' ? 'nav-active' : ''} href="#validation" onClick={openValidation}>Validation</a>
          <a href="#about" onClick={() => setMenuOpen(false)}>About</a>
          <span className={`header-status status-${apiStatus}`} role="status"><span className="status-dot" /> {statusLabel}</span>
        </nav>
      </div>
    </header>
  )
}

export default Header