import { useMemo, useState } from 'react'
import { FaArrowRight, FaCircleExclamation, FaGasPump, FaGaugeHigh, FaMotorcycle, FaRoad, FaWind } from 'react-icons/fa6'
import { firstValue } from '../services/normalize.js'

const initialForm = {
  motorcycle: '',
  distance: '',
  mechanicalCondition: 'Good',
  airConditions: 'Normal',
  fuelPrice: '',
  customMileage: '',
}

function SearchForm({ bikes, isLoading, onSubmit }) {
  const [form, setForm] = useState(initialForm)
  const [errors, setErrors] = useState({})
  const [suggestionsOpen, setSuggestionsOpen] = useState(false)
  const [activeSuggestionIndex, setActiveSuggestionIndex] = useState(-1)
  const bikeOptions = useMemo(() => bikes.map((bike) => {
    const model = firstValue(bike, ['model', 'name', 'motorcycle', 'model_name'])
    const cc = firstValue(bike, ['cc', 'engine_cc', 'displacement_cc', 'engine_displacement'])
    if (!model && !cc) return null
    const brand = firstValue(bike, ['brand', 'manufacturer', 'make'])
    return { model: String(model || cc), cc: String(cc || ''), brand: String(brand || '') }
  }).filter(Boolean), [bikes])
  const searchTerm = form.motorcycle.trim().toLowerCase()
  const matchingBikes = useMemo(() => {
    if (!searchTerm) return []
    return bikeOptions.filter((bike) => [bike.model, bike.cc, bike.brand].some((value) => value.toLowerCase().includes(searchTerm))).slice(0, 7)
  }, [bikeOptions, searchTerm])
  const showSuggestions = suggestionsOpen && matchingBikes.length > 0

  function updateField(event) {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
    setErrors((current) => ({ ...current, [name]: '' }))
    if (name === 'motorcycle') {
      setSuggestionsOpen(true)
      setActiveSuggestionIndex(-1)
    }
  }

  function chooseBike(bike) {
    setForm((current) => ({ ...current, motorcycle: bike.model }))
    setErrors((current) => ({ ...current, motorcycle: '' }))
    setSuggestionsOpen(false)
    setActiveSuggestionIndex(-1)
  }

  function handleMotorcycleKeyDown(event) {
    if (event.key === 'Escape') {
      setSuggestionsOpen(false)
      setActiveSuggestionIndex(-1)
      return
    }
    if (!matchingBikes.length) return
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setSuggestionsOpen(true)
      setActiveSuggestionIndex((current) => (current + 1) % matchingBikes.length)
    }
    if (event.key === 'ArrowUp') {
      event.preventDefault()
      setSuggestionsOpen(true)
      setActiveSuggestionIndex((current) => (current <= 0 ? matchingBikes.length - 1 : current - 1))
    }
    if (event.key === 'Enter' && suggestionsOpen && activeSuggestionIndex >= 0) {
      event.preventDefault()
      chooseBike(matchingBikes[activeSuggestionIndex])
    }
  }

  function validate() {
    const nextErrors = {}
    if (!form.motorcycle.trim()) nextErrors.motorcycle = 'Enter a motorcycle model or engine capacity.'
    if (!form.distance || !Number.isFinite(Number(form.distance)) || Number(form.distance) <= 0) {
      nextErrors.distance = 'Enter a trip distance greater than zero.'
    }
    if (!form.fuelPrice || !Number.isFinite(Number(form.fuelPrice)) || Number(form.fuelPrice) <= 0) {
      nextErrors.fuelPrice = 'Enter a fuel price greater than zero.'
    }
    if (form.customMileage && (!Number.isFinite(Number(form.customMileage)) || Number(form.customMileage) <= 0)) {
      nextErrors.customMileage = 'Mileage must be greater than zero.'
    }
    if (!['Good', 'Average', 'Poor'].includes(form.mechanicalCondition)) {
      nextErrors.mechanicalCondition = 'Choose a listed motorcycle condition.'
    }
    if (!['Strong', 'Normal', 'None'].includes(form.airConditions)) {
      nextErrors.airConditions = 'Choose a listed air condition.'
    }
    setErrors(nextErrors)
    return Object.keys(nextErrors).length === 0
  }

  function handleSubmit(event) {
    event.preventDefault()
    if (isLoading || !validate()) return

    const request = {
      motorcycle: form.motorcycle.trim(),
      distance_km: Number(form.distance),
      mechanical_condition: form.mechanicalCondition,
      air_conditions: form.airConditions,
      fuel_price_per_litre: Number(form.fuelPrice),
    }
    if (form.customMileage) request.custom_mileage_kmpl = Number(form.customMileage)
    onSubmit(request)
  }

  function fieldError(name, id) {
    return errors[name] ? <span id={id} role="alert" className="field-error"><FaCircleExclamation aria-hidden="true" /> {errors[name]}</span> : null
  }

  return (
    <form className="trip-form" onSubmit={handleSubmit} noValidate>
      <div className="form-primary">
        <div className="field field-wide motorcycle-field">
          <label className="field-label" htmlFor="motorcycle"><FaMotorcycle aria-hidden="true" /> MOTORCYCLE / CC</label>
          <div className="motorcycle-search">
            <input id="motorcycle" name="motorcycle" value={form.motorcycle} onChange={updateField} onFocus={() => setSuggestionsOpen(true)} onKeyDown={handleMotorcycleKeyDown} placeholder="e.g. Honda CB350 or 350" autoComplete="off" role="combobox" aria-autocomplete="list" aria-expanded={showSuggestions} aria-controls="motorcycle-suggestions" aria-activedescendant={activeSuggestionIndex >= 0 ? `motorcycle-option-${activeSuggestionIndex}` : undefined} aria-invalid={Boolean(errors.motorcycle)} aria-describedby={errors.motorcycle ? 'motorcycle-error' : 'motorcycle-hint'} />
            {showSuggestions && (
              <div className="bike-suggestions" id="motorcycle-suggestions" role="listbox" aria-label="Motorcycle matches">
                {matchingBikes.map((bike, index) => (
                  <button className={`bike-suggestion ${activeSuggestionIndex === index ? 'suggestion-active' : ''}`} id={`motorcycle-option-${index}`} key={`${bike.model}-${bike.cc}`} type="button" role="option" aria-selected={activeSuggestionIndex === index} onMouseDown={(event) => event.preventDefault()} onClick={() => chooseBike(bike)}>
                    <strong>{bike.model}</strong><span>{[bike.brand, bike.cc && `${bike.cc} cc`].filter(Boolean).join(' · ')}</span>
                  </button>
                ))}
              </div>
            )}
          </div>
          {errors.motorcycle ? <span id="motorcycle-error">{fieldError('motorcycle')}</span> : searchTerm && bikes.length > 0 && matchingBikes.length === 0 ? <span className="field-hint" id="motorcycle-hint">No catalogue match. You can still submit this model or CC for backend lookup.</span> : <span className="field-hint" id="motorcycle-hint">Search the catalogue by model or engine capacity.</span>}
        </div>

        <label className="field" htmlFor="distance">
          <span className="field-label"><FaRoad aria-hidden="true" /> TRIP DISTANCE</span>
          <span className="input-with-unit"><input id="distance" name="distance" value={form.distance} onChange={updateField} type="number" min="0.1" step="any" placeholder="240" aria-invalid={Boolean(errors.distance)} aria-describedby={errors.distance ? 'distance-error' : undefined} /><span>km</span></span>
          {errors.distance && <span id="distance-error">{fieldError('distance')}</span>}
        </label>

        <label className="field" htmlFor="fuelPrice">
          <span className="field-label"><FaGasPump aria-hidden="true" /> FUEL PRICE</span>
          <span className="input-with-unit"><input id="fuelPrice" name="fuelPrice" value={form.fuelPrice} onChange={updateField} type="number" min="0.01" step="any" placeholder="105" aria-invalid={Boolean(errors.fuelPrice)} aria-describedby={errors.fuelPrice ? 'fuel-price-error' : undefined} /><span>/ L</span></span>
          {errors.fuelPrice && <span id="fuel-price-error">{fieldError('fuelPrice')}</span>}
        </label>

        <label className="field field-wide" htmlFor="customMileage">
          <span className="field-label"><FaGaugeHigh aria-hidden="true" /> PERSONAL MILEAGE <i>OPTIONAL</i></span>
          <span className="input-with-unit"><input id="customMileage" name="customMileage" value={form.customMileage} onChange={updateField} type="number" min="0.1" step="any" placeholder="Use motorcycle base mileage" aria-invalid={Boolean(errors.customMileage)} aria-describedby={errors.customMileage ? 'custom-mileage-error' : undefined} /><span>km/L</span></span>
          {errors.customMileage && <span id="custom-mileage-error">{fieldError('customMileage')}</span>}
        </label>
      </div>

      <div className="form-settings" aria-label="Riding conditions">
        <div className="settings-heading"><span>RIDE CONDITIONS</span><span className="settings-index">02</span></div>
        <label className="field" htmlFor="mechanicalCondition">
          <span className="field-label"><FaMotorcycle aria-hidden="true" /> MECHANICAL CONDITION</span>
          <select id="mechanicalCondition" name="mechanicalCondition" value={form.mechanicalCondition} onChange={updateField} aria-invalid={Boolean(errors.mechanicalCondition)} aria-describedby={errors.mechanicalCondition ? 'mechanicalCondition-error' : undefined}>
            <option value="Good">Good</option><option value="Average">Average</option><option value="Poor">Poor</option>
          </select>
          {errors.mechanicalCondition && fieldError('mechanicalCondition', 'mechanicalCondition-error')}
        </label>
        <label className="field" htmlFor="airConditions">
          <span className="field-label"><FaWind aria-hidden="true" /> AIR CONDITIONS</span>
          <select id="airConditions" name="airConditions" value={form.airConditions} onChange={updateField} aria-invalid={Boolean(errors.airConditions)} aria-describedby={errors.airConditions ? 'airConditions-error' : undefined}>
            <option value="Strong">Strong</option><option value="Normal">Normal</option><option value="None">None</option>
          </select>
          {errors.airConditions && fieldError('airConditions', 'airConditions-error')}
        </label>
        <p className="settings-note">Condition choices are sent with your trip request.</p>
      </div>

      <div className="form-submit-row">
        <p>All estimates are informational. Ride within local limits.</p>
        <button className="button-primary" type="submit" disabled={isLoading}>
          <span>{isLoading ? 'CALCULATING' : 'CALCULATE TRIP'}</span><FaArrowRight aria-hidden="true" />
        </button>
      </div>
    </form>
  )
}

export default SearchForm