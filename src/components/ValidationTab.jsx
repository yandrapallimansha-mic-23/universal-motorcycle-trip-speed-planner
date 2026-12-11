import { Suspense, lazy, useMemo } from 'react'
import { FaCircleInfo, FaTriangleExclamation } from 'react-icons/fa6'
import { firstValue, getPayloadContent, getValidationRows, formatMetric } from '../services/normalize.js'
import Loading from './Loading.jsx'

const FuelChart = lazy(() => import('./FuelChart.jsx'))

function ValidationTab({ data, isLoading, error }) {
  const rows = useMemo(() => getValidationRows(data), [data])
  const chartData = rows.map((row, index) => ({
    name: firstValue(row, ['motorcycle', 'motorcycle_name', 'bike_name', 'profile']) || `Trip ${index + 1}`,
    Estimated: Number(firstValue(row, ['estimated_fuel_consumption', 'estimated_fuel_litres', 'estimated_litres', 'estimated'])),
    Actual: Number(firstValue(row, ['actual_fuel_consumption', 'actual_fuel_litres', 'actual_litres', 'actual'])),
  })).filter((row) => Number.isFinite(row.Estimated) && Number.isFinite(row.Actual))
  const response = getPayloadContent(data)
  const mape = firstValue(response, ['mape_percent', 'mape', 'mean_absolute_percentage_error'])
  const accuracy = firstValue(response, ['accuracy_percent', 'prediction_accuracy'])

  if (isLoading) return <Loading label="Loading validation records" />

  return (
    <div className="validation-content">
      {error && <div className="notice notice-error" role="alert"><FaTriangleExclamation aria-hidden="true" /><div><strong>Validation data could not be loaded</strong><p>{error}</p></div></div>}
      <div className="validation-summary">
        <div><span>VALIDATION RECORDS</span><strong>{rows.length}</strong><small>Returned by the backend</small></div>
        <div><span>MEAN ABSOLUTE PERCENTAGE ERROR</span><strong>{mape === undefined ? '—' : formatMetric(mape, '%')}</strong><small>Target noted in project brief: below 8%</small></div>
        <div><span>PREDICTION ACCURACY</span><strong>{accuracy === undefined ? '—' : formatMetric(accuracy, '%')}</strong><small>Reported by validation API</small></div>
      </div>

      <div className="validation-chart-panel">
        <div className="chart-heading"><div><p className="eyebrow">FUEL COMPARISON</p><h3 id="fuel-chart-title">Estimated versus actual</h3></div><span>LITRES</span></div>
        {chartData.length ? (
          <>
            <p className="visually-hidden" id="fuel-chart-description">Bar chart comparing estimated and actual fuel consumption in litres for each motorcycle. Focus the chart and use the arrow keys to explore its data.</p>
            <div className="chart-wrap" role="group" aria-labelledby="fuel-chart-title" aria-describedby="fuel-chart-description">
            <Suspense fallback={<div className="chart-empty" role="status">Loading fuel comparison chart</div>}>
              <FuelChart data={chartData} />
            </Suspense>
            </div>
          </>
        ) : (
          <div className="chart-empty" role="status"><FaCircleInfo aria-hidden="true" /><p>Fuel comparisons appear when validation records include estimated and actual consumption values.</p></div>
        )}
      </div>

      <div className="validation-table-wrap">
        <div className="table-heading"><h3>Trip records</h3><span>{rows.length} {rows.length === 1 ? 'RECORD' : 'RECORDS'}</span></div>
        {rows.length ? (
          <div className="table-scroll"><table aria-label="Trip validation records">
            <thead><tr><th scope="col">Motorcycle</th><th scope="col">Condition</th><th scope="col">Air</th><th scope="col">Distance</th><th scope="col">Profile</th><th scope="col">Est. fuel</th><th scope="col">Actual fuel</th><th scope="col">Variance</th></tr></thead>
            <tbody>{rows.map((row, index) => (
              <tr key={row.id || row._id || index}>
                <td>{firstValue(row, ['motorcycle', 'motorcycle_name', 'bike_name', 'model']) || '—'}</td>
                <td>{firstValue(row, ['mechanical_condition', 'condition']) || '—'}</td>
                <td>{firstValue(row, ['air_conditions', 'air_condition', 'weather']) || '—'}</td>
                <td>{formatMetric(firstValue(row, ['distance_km', 'trip_distance', 'distance']), 'km')}</td>
                <td>{firstValue(row, ['profile', 'cruising_profile', 'option']) || '—'}</td>
                <td>{formatMetric(firstValue(row, ['estimated_fuel_consumption', 'estimated_fuel_litres', 'estimated_litres', 'estimated']), 'L')}</td>
                <td>{formatMetric(firstValue(row, ['actual_fuel_consumption', 'actual_fuel_litres', 'actual_litres', 'actual']), 'L')}</td>
                <td>{formatMetric(firstValue(row, ['variance_percent', 'variance', 'error_percent']), '%')}</td>
              </tr>
            ))}</tbody>
          </table></div>
        ) : (
          <div className="table-empty"><FaCircleInfo aria-hidden="true" /><span>No validation records returned. The backend owns actual trip measurements and accuracy calculations.</span></div>
        )}
      </div>
      <p className="validation-footnote">Accuracy and MAPE values are displayed only when provided by the validation API; the frontend does not calculate or fabricate validation results.</p>
    </div>
  )
}

export default ValidationTab