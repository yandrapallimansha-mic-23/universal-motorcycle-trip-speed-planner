import { useEffect, useState } from 'react'
import { FaArrowRight, FaCircleInfo, FaTriangleExclamation } from 'react-icons/fa6'
import Header from './components/Header.jsx'
import SearchForm from './components/SearchForm.jsx'
import BikeSpecCard from './components/BikeSpecCard.jsx'
import ComparisonGrid from './components/ComparisonGrid.jsx'
import ValidationTab from './components/ValidationTab.jsx'
import Loading from './components/Loading.jsx'
import Footer from './components/Footer.jsx'
import { calculateTrip, getBikes, validateTrips, getApiStatus, getErrorMessage } from './services/api.js'
import { findBike, getBikeList, getPlanBike } from './services/normalize.js'
import './App.css'

function App() {
  const [bikes, setBikes] = useState([])
  const [bikeError, setBikeError] = useState('')
  const [apiStatus, setApiStatus] = useState('checking')
  const [tripResult, setTripResult] = useState(null)
  const [tripError, setTripError] = useState('')
  const [tripLoading, setTripLoading] = useState(false)
  const [tripRequest, setTripRequest] = useState(null)
  const [activeView, setActiveView] = useState('plan')
  const [validationResult, setValidationResult] = useState(null)
  const [validationFetched, setValidationFetched] = useState(false)
  const [validationError, setValidationError] = useState('')
  const [validationLoading, setValidationLoading] = useState(false)

  useEffect(() => {
    let isCurrent = true
    getBikes()
      .then(({ data }) => {
        if (isCurrent) {
          setBikes(getBikeList(data))
          setBikeError('')
          setApiStatus('online')
        }
      })
      .catch((error) => {
        if (isCurrent) {
          setBikeError(getErrorMessage(error))
          setApiStatus(getApiStatus(error))
        }
      })
    return () => { isCurrent = false }
  }, [])

  async function handlePlanTrip(request) {
    setTripLoading(true)
    setTripError('')
    setTripResult(null)
    setTripRequest(request)
    setActiveView('plan')
    setValidationFetched(false)
    setValidationResult(null)
    try {
      const { data } = await calculateTrip(request)
      setTripResult(data)
      setBikeError('')
      setApiStatus('online')
      window.setTimeout(() => document.getElementById('trip-results')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 50)
    } catch (error) {
      setTripError(getErrorMessage(error))
      setApiStatus(getApiStatus(error))
    } finally {
      setTripLoading(false)
    }
  }

  async function handleOpenValidation() {
    setActiveView('validation')
    if (validationFetched) return
    setValidationLoading(true)
    setValidationError('')
    try {
      const { data } = await validateTrips(tripRequest ?? {})
      setValidationResult(data)
      setValidationFetched(true)
      setApiStatus('online')
    } catch (error) {
      setValidationError(getErrorMessage(error))
      setApiStatus(getApiStatus(error))
    } finally {
      setValidationLoading(false)
    }
  }

  function handleOpenPlan() {
    setActiveView('plan')
  }

  const planBike = getPlanBike(tripResult)
  const selectedBike = planBike || findBike(bikes, tripRequest?.motorcycle)

  return (
    <div className="app-shell">
      <Header activeView={activeView} apiStatus={apiStatus} onPlan={handleOpenPlan} onValidation={handleOpenValidation} />
      <main>
        <section className="intro-band" aria-labelledby="page-title">
          <div className="page-wrap intro-layout">
            <div className="intro-copy">
              <p className="eyebrow"><span className="status-dot" /> TRIP PLANNER / FIELD NOTES 01</p>
              <h1 id="page-title">Make the miles<br /><span>make sense.</span></h1>
              <p className="intro-description">Compare fuel, time and spend before you set off. Your route estimates come from the connected planner API.</p>
            </div>
            <div className="intro-aside">
              <img src="https://images.unsplash.com/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=1200&q=85" alt="Motorcycle prepared for a road trip" />
              <div className="aside-overlay"><span>FIELD GUIDE / 01</span><strong>Find your pace.</strong><small>FUEL · TIME · DISTANCE</small></div>
              <span className="aside-index">PLANNING, NOT A PROMISE</span>
            </div>
          </div>
        </section>

        <div className="page-wrap workspace">
          {bikeError && <div className="notice notice-warn" role="status"><FaTriangleExclamation aria-hidden="true" /><span>Motorcycle catalogue could not be loaded: {bikeError} You can still submit a model or CC for backend lookup.</span></div>}
          <section className="planner-section" id="trip-form" aria-labelledby="planner-heading">
            <div className="section-heading"><div><p className="eyebrow">START WITH THE BASICS</p><h2 id="planner-heading">Your ride details</h2></div><span className="section-number">01</span></div>
            <SearchForm bikes={bikes} isLoading={tripLoading} onSubmit={handlePlanTrip} />
          </section>
          {tripLoading && <Loading label="Working out your trip options" />}
          {tripError && <div className="notice notice-error" role="alert"><FaTriangleExclamation aria-hidden="true" /><div><strong>Trip plan could not be loaded</strong><p>{tripError}</p><small>Check that the Flask API is available at the configured API URL and that its request schema matches the README.</small></div></div>}

          <section className={`results-section ${activeView === 'validation' ? 'is-hidden' : ''}`} id="trip-results" aria-labelledby="results-heading">
            <div className="section-heading results-heading"><div><p className="eyebrow">THE ROUTE, THREE WAYS</p><h2 id="results-heading">Trip comparison</h2></div><span className="section-number">02</span></div>
            {tripResult ? <>
              <div className="results-grid"><BikeSpecCard bike={selectedBike} /><div className="results-main"><ComparisonGrid data={tripResult} /></div></div>
              <div className="safety-note"><FaCircleInfo aria-hidden="true" /><p>Estimates are for planning only, not riding instructions. Follow posted speed limits and ride to the conditions. The backend must enforce applicable legal and safe limits.</p></div>
            </> : <div className="empty-results"><div className="empty-mark" aria-hidden="true">03</div><div><h3>Your comparison will land here.</h3><p>Enter your motorcycle and trip details above. Estimated mileage, fuel, cost and duration will appear when the API responds.</p></div><a href="#trip-form" className="empty-link" aria-label="Return to trip form"><FaArrowRight aria-hidden="true" /></a></div>}
          </section>

          <section className={`validation-section ${activeView !== 'validation' ? 'is-hidden' : ''}`} id="validation" aria-labelledby="validation-heading">
            <div className="section-heading"><div><p className="eyebrow">ESTIMATED / ACTUAL</p><h2 id="validation-heading">Validation desk</h2></div><span className="section-number">03</span></div>
            {activeView === 'validation' && <ValidationTab data={validationResult} isLoading={validationLoading} error={validationError} />}
          </section>
        </div>
      </main>
      <Footer />
    </div>
  )
}

export default App
