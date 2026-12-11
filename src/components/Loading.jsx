import { FaMotorcycle } from 'react-icons/fa6'

function Loading({ label = 'Loading trip information' }) {
  return (
    <div className="loading-state" role="status" aria-live="polite">
      <span className="loading-icon"><FaMotorcycle aria-hidden="true" /></span>
      <span><strong>{label}</strong><small>Waiting for the planner service</small></span>
      <span className="loading-track"><i /></span>
    </div>
  )
}

export default Loading