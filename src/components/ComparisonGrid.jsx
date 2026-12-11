import { FaCircleInfo } from 'react-icons/fa6'
import ComparisonCard from './ComparisonCard.jsx'
import { firstValue, getComparisons } from '../services/normalize.js'

const profileFor = (option, index) => {
  const profile = String(firstValue(option, ['profile', 'type', 'name', 'title']) || '').toLowerCase().replaceAll('-', '_').replaceAll(' ', '_')
  if (profile.includes('relax') || profile.includes('pillion')) return 'relaxed'
  if (profile.includes('time') || profile.includes('fast')) return 'time'
  if (profile.includes('fuel') || profile.includes('sweet') || profile.includes('efficient')) return 'efficient'
  return ['efficient', 'relaxed', 'time'][index] || 'efficient'
}

function ComparisonGrid({ data }) {
  const comparisons = getComparisons(data)
  const profileOrder = ['efficient', 'relaxed', 'time']
  const optionsByProfile = new Map()

  comparisons.forEach((option, index) => {
    const profile = profileFor(option, index)
    if (!optionsByProfile.has(profile)) optionsByProfile.set(profile, option)
  })
  const missingProfiles = profileOrder.filter((profile) => !optionsByProfile.has(profile))

  return (
    <div className="comparison-area">
      <div className="comparison-intro"><span>COMPARE PROFILES</span><span>RESULTS FROM BACKEND</span></div>
      <div className="comparison-grid">
        {profileOrder.map((profile) => (
          <ComparisonCard key={profile} option={optionsByProfile.get(profile)} profile={profile} featured={profile === 'efficient'} />
        ))}
      </div>
      {missingProfiles.length > 0 && (
        <div className="response-note"><FaCircleInfo aria-hidden="true" /><p>The API did not return all 3 distinct comparison profiles. Missing estimates are left blank; confirm the response includes the fuel-efficient, relaxed/pillion, and time-saving profiles.</p></div>
      )}
    </div>
  )
}

export default ComparisonGrid