import { useState } from 'react'
import { FaGaugeHigh, FaGasPump, FaGear, FaMotorcycle, FaRoad } from 'react-icons/fa6'
import { firstValue } from '../services/normalize.js'

const specifications = [
  { label: 'ENGINE', keys: ['engine_cc', 'cc', 'displacement_cc', 'engine_displacement', 'displacement'], unit: 'cc', icon: FaGear },
  { label: 'MAX POWER', keys: ['max_power', 'max_power_bhp', 'maximum_power', 'maximum_power_bhp', 'power'], unit: '', icon: FaGaugeHigh },
  { label: 'MAX TORQUE', keys: ['max_torque', 'max_torque_nm', 'maximum_torque', 'torque'], unit: '', icon: FaGear },
  { label: 'FUEL TANK', keys: ['fuel_tank_capacity_l', 'fuel_tank_capacity', 'fuel_tank_capacity_litres', 'tank_capacity_litres', 'fuel_capacity'], unit: 'L', icon: FaGasPump },
  { label: 'TOP SPEED', keys: ['top_speed_kmh', 'top_speed_kph', 'top_speed', 'maximum_speed'], unit: 'km/h', icon: FaRoad },
  { label: 'CLAIMED MILEAGE', keys: ['manufacturer_claimed_mileage', 'base_mileage_kmpl', 'base_mileage', 'mileage'], unit: 'km/L', icon: FaGasPump },
  { label: 'SWEET SPOT', keys: ['sweet_spot_speed_kmh', 'sweet_spot_speed_kph', 'sweet_spot_speed', 'sweet_spot'], unit: 'km/h', icon: FaGaugeHigh },
]

function BikeSpecCard({ bike }) {
  const [failedImageUrl, setFailedImageUrl] = useState('')
  const name = firstValue(bike, ['model', 'name', 'motorcycle', 'model_name']) || 'Motorcycle details'
  const brand = firstValue(bike, ['brand', 'manufacturer', 'make'])
  const category = firstValue(bike, ['category', 'type', 'segment'])
  const image = firstValue(bike, ['image_url', 'imageUrl', 'image', 'photo_url'])
  const dataSource = firstValue(bike, ['data_source_url'])
  const verificationStatus = firstValue(bike, ['verification_status'])
  const imageUrl = typeof image === 'string' && image ? image : '/images/motorcycle-fallback.svg'

  return (
    <article className="bike-spec-panel">
      <div className="bike-panel-head">
        <div><p className="eyebrow">MACHINE PROFILE</p><h3>{name}</h3></div>
        <span className="bike-panel-icon"><FaMotorcycle aria-hidden="true" /></span>
      </div>
      <div className="bike-image-wrap">
        <img src={failedImageUrl === imageUrl ? '/images/motorcycle-fallback.svg' : imageUrl} alt={`${name} motorcycle`} onError={() => setFailedImageUrl(imageUrl)} />
        <div className="bike-image-caption"><span>{brand || 'MOTORCYCLE'}</span><span>{category || 'SPECIFICATIONS'}</span></div>
      </div>
      <dl className="spec-list">
        {specifications.map(({ label, keys, unit, icon: Icon }) => {
          const value = firstValue(bike, keys)
          const extraUnit = typeof value === 'string' && /[a-zA-Z/]/.test(value) ? '' : unit
          return (
            <div className="spec-row" key={label}>
              <dt><Icon aria-hidden="true" /> {label}</dt>
              <dd>{value === undefined ? '—' : `${value}${extraUnit ? ` ${extraUnit}` : ''}`}</dd>
            </div>
          )
        })}
      </dl>
      <p className="panel-footnote">
        Specifications are supplied by the motorcycle API
        {verificationStatus ? ` (${verificationStatus})` : ''}.
        {dataSource && <> <a href={dataSource} target="_blank" rel="noreferrer">View source</a>.</>}
      </p>
    </article>
  )
}

export default BikeSpecCard