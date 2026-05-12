import { useEffect, useState } from 'react'
import createPlotlyComponent from 'react-plotly.js/factory'
import Plotly from 'plotly.js-dist-min'
import LoadingSpinner, { ErrorPanel } from '../components/LoadingSpinner'
import { fetchEntities } from '../api'

const Plot = createPlotlyComponent(Plotly)

const TYPE_COLOR = {
  ORG: '#6366f1',
  PRODUCT: '#22c55e',
  PERSON: '#f59e0b',
  GPE: '#3b82f6',
  LOC: '#14b8a6',
  WORK_OF_ART: '#a855f7',
  NORP: '#f43f5e',
}

const TYPE_LABEL = {
  ORG: 'Organization',
  PRODUCT: 'Product',
  PERSON: 'Person',
  GPE: 'Country / City',
  LOC: 'Location',
  WORK_OF_ART: 'Work of Art',
  NORP: 'Nationality / Group',
}

export default function EntityMap() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedType, setSelectedType] = useState('All')

  useEffect(() => {
    fetchEntities()
      .then(setData)
      .catch(e => setError(e.response?.data?.detail ?? e.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner message="Loading entity data…" />
  if (error) return <ErrorPanel message={error} />

  const entityTypes = ['All', ...Object.keys(data.type_counts)]

  const filtered =
    selectedType === 'All'
      ? data.top_entities.slice(0, 20)
      : (data.type_counts[selectedType] ?? [])
          .slice(0, 20)
          .map(e => ({ ...e, type: selectedType }))

  const chartHeight = Math.max(280, filtered.length * 30 + 60)

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold text-slate-800">Entity Map</h1>

      {/* Type filter tabs */}
      <div className="flex flex-wrap gap-2">
        {entityTypes.map(type => (
          <button
            key={type}
            onClick={() => setSelectedType(type)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              selectedType === type
                ? 'bg-indigo-600 text-white'
                : 'bg-white text-slate-600 border border-slate-300 hover:bg-slate-50'
            }`}
          >
            {type === 'All' ? 'All Types' : TYPE_LABEL[type] ?? type}
          </button>
        ))}
      </div>

      {/* Bar chart */}
      <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
        <Plot
          data={[
            {
              type: 'bar',
              orientation: 'h',
              x: filtered.map(e => e.count),
              y: filtered.map(e => e.text),
              customdata: filtered.map(e => e.type),
              marker: {
                color: filtered.map(e => TYPE_COLOR[e.type] ?? '#6366f1'),
                opacity: 0.85,
              },
              text: filtered.map(e => e.count),
              textposition: 'outside',
              hovertemplate: '<b>%{y}</b><br>Type: %{customdata}<br>Mentions: %{x}<extra></extra>',
            },
          ]}
          layout={{
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
            font: { family: 'Inter, sans-serif', color: '#334155', size: 11 },
            height: chartHeight,
            margin: { t: 16, r: 60, b: 40, l: 160 },
            yaxis: { autorange: 'reversed' },
            xaxis: { title: 'Mention Count' },
          }}
          config={{ displayModeBar: false, responsive: true }}
          style={{ width: '100%' }}
        />
      </div>

      {/* Legend */}
      <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
        <h2 className="text-sm font-semibold text-slate-700 mb-3">Entity Types</h2>
        <div className="grid grid-cols-4 gap-3">
          {Object.entries(TYPE_LABEL).map(([type, label]) => (
            <button
              key={type}
              onClick={() => setSelectedType(type)}
              className="flex items-center gap-2 hover:bg-slate-50 rounded-lg p-1.5 transition-colors text-left"
            >
              <div
                className="w-3 h-3 rounded-full flex-shrink-0"
                style={{ backgroundColor: TYPE_COLOR[type] }}
              />
              <div>
                <p className="text-xs font-semibold text-slate-700">{type}</p>
                <p className="text-xs text-slate-400">{label}</p>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
        <h2 className="text-sm font-semibold text-slate-700 mb-3">
          {selectedType === 'All' ? 'Top 20 Entities' : `Top ${TYPE_LABEL[selectedType] ?? selectedType} Entities`}
        </h2>
        <table className="w-full text-xs">
          <thead>
            <tr className="border-b border-slate-200 text-left">
              {['#', 'Entity', 'Type', 'Mentions'].map(h => (
                <th key={h} className="text-slate-500 font-semibold uppercase tracking-wide pb-2 pr-4">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {filtered.map((entity, i) => (
              <tr key={i}>
                <td className="py-1.5 pr-4 text-slate-400">{i + 1}</td>
                <td className="py-1.5 pr-4 font-medium text-slate-800">{entity.text}</td>
                <td className="py-1.5 pr-4">
                  <span
                    className="px-2 py-0.5 rounded-full text-xs font-medium text-white"
                    style={{ backgroundColor: TYPE_COLOR[entity.type] ?? '#6366f1' }}
                  >
                    {entity.type}
                  </span>
                </td>
                <td className="py-1.5 text-slate-700 font-semibold">{entity.count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
