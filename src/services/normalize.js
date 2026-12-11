export function firstValue(record, keys) {
  if (!record || typeof record !== 'object') return undefined
  for (const key of keys) {
    const value = record[key]
    if (value !== undefined && value !== null && value !== '') return value
  }
  return undefined
}

export function getPayloadContent(payload) {
  const content = firstValue(payload, ['data'])
  return content && typeof content === 'object' && !Array.isArray(content) ? content : payload
}

export function getBikeList(payload) {
  if (Array.isArray(payload)) return payload
  const list = firstValue(payload, ['bikes', 'motorcycles', 'results', 'data'])
  if (Array.isArray(list)) return list
  if (list && typeof list === 'object') {
    const nestedList = firstValue(list, ['bikes', 'motorcycles', 'results'])
    return Array.isArray(nestedList) ? nestedList : []
  }
  return []
}

export function findBike(bikes, query) {
  if (!query || !Array.isArray(bikes)) return null
  const normalizedQuery = String(query).trim().toLowerCase()
  return bikes.find((bike) => {
    const name = firstValue(bike, ['model', 'name', 'motorcycle', 'model_name'])
    const cc = firstValue(bike, ['cc', 'engine_cc', 'displacement_cc', 'engine_displacement'])
    return [name, cc].some((value) => String(value ?? '').toLowerCase() === normalizedQuery)
  }) || null
}

export function getPlanBike(payload) {
  const content = getPayloadContent(payload)
  return firstValue(content, ['bike', 'motorcycle', 'vehicle']) || null
}

export function getComparisons(payload) {
  const content = getPayloadContent(payload)
  const comparisons = firstValue(content, ['comparisons', 'options', 'profiles', 'scenarios'])
  if (Array.isArray(comparisons)) return comparisons
  if (comparisons && typeof comparisons === 'object') {
    return Object.entries(comparisons).map(([key, value]) => ({ profile: key, ...value }))
  }
  const namedProfiles = ['fuel_efficient', 'sweet_spot', 'relaxed', 'pillion', 'time_saving', 'time_saver']
  return namedProfiles.flatMap((key) => content?.[key] ? [{ profile: key, ...content[key] }] : [])
}

export function getValidationRows(payload) {
  if (Array.isArray(payload)) return payload
  const rows = firstValue(payload, ['records', 'validations', 'results', 'data'])
  if (Array.isArray(rows)) return rows
  if (rows && typeof rows === 'object') {
    const nestedRows = firstValue(rows, ['records', 'validations', 'results'])
    if (Array.isArray(nestedRows)) return nestedRows
  }
  return payload && typeof payload === 'object' && Object.keys(payload).length ? [payload] : []
}

export function formatMetric(value, unit = '') {
  if (value === undefined || value === null || value === '') return '—'
  if (typeof value === 'number' && Number.isFinite(value)) {
    return `${new Intl.NumberFormat(undefined, { maximumFractionDigits: 1 }).format(value)}${unit ? ` ${unit}` : ''}`
  }
  const text = String(value)
  return unit && !text.toLowerCase().includes(unit.toLowerCase()) ? `${text} ${unit}` : text
}