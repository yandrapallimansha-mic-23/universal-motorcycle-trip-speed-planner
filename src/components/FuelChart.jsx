import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

function FuelChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart accessibilityLayer data={data} margin={{ top: 12, right: 12, left: 0, bottom: 8 }}>
        <CartesianGrid strokeDasharray="3 5" vertical={false} stroke="#274578" />
        <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#a9c5e8', fontSize: 11 }} />
        <YAxis axisLine={false} tickLine={false} tick={{ fill: '#a9c5e8', fontSize: 11 }} />
        <Tooltip contentStyle={{ color: '#ffffff', background: '#0b2860', border: '1px solid #274578', borderRadius: 4, fontFamily: 'Manrope, sans-serif' }} />
        <Legend verticalAlign="top" align="right" iconType="circle" />
        <Bar dataKey="Estimated" fill="#22c7f2" radius={[3, 3, 0, 0]} maxBarSize={38} />
        <Bar dataKey="Actual" fill="#16b9e8" radius={[3, 3, 0, 0]} maxBarSize={38} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export default FuelChart