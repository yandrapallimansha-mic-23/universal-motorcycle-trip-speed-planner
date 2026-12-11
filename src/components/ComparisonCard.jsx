import { FaArrowDown, FaArrowUp, FaClock, FaGasPump, FaGaugeHigh, FaRoute } from 'react-icons/fa6'
import { firstValue, formatMetric } from '../services/normalize.js'

const profileDetails = {
  efficient: { title: 'Fuel-efficient', subTitle: 'Sweet spot', index: '01', tone: 'green' },
  relaxed: { title: 'Relaxed pace', subTitle: 'Pillion cruising', index: '02', tone: 'blue' },
  time: { title: 'Time-saving', subTitle: 'Cruise estimate', index: '03', tone: 'yellow' },
}

function ComparisonCard({ option, profile, featured = false }) {
  const details = profileDetails[profile]
  const hasOption = Boolean(option)
  const speed = firstValue(option, ['estimated_speed_kmh', 'cruising_speed_kmh', 'cruising_speed', 'estimated_speed', 'speed_kmh', 'speed'])
  const mileage = firstValue(option, ['estimated_mileage_kmpl', 'mileage_kmpl', 'estimated_mileage', 'mileage'])
  const fuel = firstValue(option, ['fuel_consumption_litres', 'fuel_consumption_liters', 'estimated_fuel_litres', 'estimated_fuel_consumption', 'fuel_litres', 'fuel_consumption'])
  const cost = firstValue(option, ['fuel_cost', 'estimated_fuel_cost', 'fuel_expense', 'cost'])
  const duration = firstValue(option, ['travel_duration', 'estimated_travel_time', 'duration', 'estimated_duration', 'travel_time'])
  const timeDifference = firstValue(option, ['time_difference', 'estimated_time_difference', 'time_saved', 'time_difference_hours'])
  const extraFuel = firstValue(option, ['additional_fuel_consumption', 'additional_fuel_litres', 'extra_fuel_litres', 'additional_fuel'])
  const extraCost = firstValue(option, ['additional_fuel_cost', 'extra_cost', 'additional_cost'])

  return (
    <article className={`comparison-card tone-${details.tone} ${featured ? 'comparison-featured' : ''}`}>
      <div className="comparison-topline"><span>{details.index} / OPTION</span>{featured && <span className="recommended-tag">SWEET SPOT</span>}</div>
      <div className="comparison-title"><div><h3>{details.title}</h3><p>{details.subTitle}</p></div><span className="profile-glyph"><FaGaugeHigh aria-hidden="true" /></span></div>
      <div className="primary-metric"><strong>{formatMetric(speed, 'km/h')}</strong><span>EST. CRUISING SPEED</span></div>
      <div className="comparison-metrics">
        <div className="metric-row"><span><FaGaugeHigh aria-hidden="true" /> MILEAGE</span><strong>{formatMetric(mileage, 'km/L')}</strong></div>
        <div className="metric-row"><span><FaGasPump aria-hidden="true" /> FUEL</span><strong>{formatMetric(fuel, 'L')}</strong></div>
        <div className="metric-row"><span><FaRoute aria-hidden="true" /> FUEL COST</span><strong>{cost === undefined ? '—' : formatMetric(cost)}</strong></div>
        <div className="metric-row"><span><FaClock aria-hidden="true" /> TRAVEL TIME</span><strong>{formatMetric(duration)}</strong></div>
      </div>
      {!hasOption && <p className="profile-pending">No estimate returned for this profile.</p>}
      {profile === 'time' && (timeDifference !== undefined || extraFuel !== undefined || extraCost !== undefined) && (
        <div className="time-delta">
          {timeDifference !== undefined && <span>{Number(timeDifference) < 0 ? <FaArrowDown aria-hidden="true" /> : <FaArrowUp aria-hidden="true" />} Time difference: {formatMetric(timeDifference)}</span>}
          {extraFuel !== undefined && <span>Additional fuel: {formatMetric(extraFuel, 'L')}</span>}
          {extraCost !== undefined && <span>Additional cost: {formatMetric(extraCost)}</span>}
        </div>
      )}
    </article>
  )
}

export default ComparisonCard