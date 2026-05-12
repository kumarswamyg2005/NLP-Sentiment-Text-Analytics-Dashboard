import { useEffect, useState } from 'react'
import createPlotlyComponent from 'react-plotly.js/factory'
import Plotly from 'plotly.js-dist-min'
import LoadingSpinner, { ErrorPanel } from '../components/LoadingSpinner'
import { fetchTopics, fetchTopicDetail } from '../api'

const Plot = createPlotlyComponent(Plotly)

const SC = { positive: '#22c55e', neutral: '#64748b', negative: '#ef4444' }
const SENT_BADGE = {
  positive: 'bg-green-100 text-green-800',
  neutral: 'bg-slate-100 text-slate-700',
  negative: 'bg-red-100 text-red-800',
}

export default function TopicExplorer() {
  const [topicsData, setTopicsData] = useState(null)
  const [selectedId, setSelectedId] = useState(null)
  const [detail, setDetail] = useState(null)
  const [loading, setLoading] = useState(true)
  const [detailLoading, setDetailLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchTopics()
      .then(data => {
        setTopicsData(data)
        const first = Object.keys(data.topic_info).find(k => k !== '-1')
        if (first) setSelectedId(first)
      })
      .catch(e => setError(e.response?.data?.detail ?? e.message))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (selectedId == null) return
    setDetailLoading(true)
    setDetail(null)
    fetchTopicDetail(selectedId)
      .then(setDetail)
      .finally(() => setDetailLoading(false))
  }, [selectedId])

  if (loading) return <LoadingSpinner message="Loading topics…" />
  if (error) return <ErrorPanel message={error} />

  const topics = Object.entries(topicsData.topic_info)
    .filter(([id]) => id !== '-1')
    .sort((a, b) => b[1].count - a[1].count)

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold text-slate-800">Topic Explorer</h1>

      {/* Topic selector */}
      <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
        <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-2">
          Select Topic
        </label>
        <select
          value={selectedId ?? ''}
          onChange={e => setSelectedId(e.target.value)}
          className="w-full p-2.5 border border-slate-300 rounded-lg text-sm text-slate-700 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          {topics.map(([id, info]) => (
            <option key={id} value={id}>
              Topic {id} — {info.name} ({info.count} reviews)
            </option>
          ))}
        </select>
      </div>

      {detailLoading && <LoadingSpinner message="Loading topic details…" />}

      {detail && !detailLoading && (
        <div className="space-y-5">
          {/* Words + Summary */}
          <div className="grid grid-cols-2 gap-5">
            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
              <h2 className="text-sm font-semibold text-slate-700 mb-2">Top Words</h2>
              <Plot
                data={[
                  {
                    type: 'bar',
                    orientation: 'h',
                    x: detail.topic_info.words.map(w => w.score),
                    y: detail.topic_info.words.map(w => w.word),
                    marker: { color: '#6366f1', opacity: 0.8 },
                    hovertemplate: '<b>%{y}</b><br>Score: %{x:.4f}<extra></extra>',
                  },
                ]}
                layout={{
                  paper_bgcolor: 'transparent',
                  plot_bgcolor: 'transparent',
                  font: { family: 'Inter, sans-serif', color: '#334155', size: 11 },
                  height: 280,
                  margin: { t: 10, r: 24, b: 36, l: 90 },
                  yaxis: { autorange: 'reversed' },
                  xaxis: { title: 'c-TF-IDF Score' },
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            </div>

            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
              <h2 className="text-sm font-semibold text-slate-700 mb-3">Topic Summary</h2>
              <div className="flex items-center gap-2 mb-3">
                <span className="bg-indigo-600 text-white text-xs font-bold px-2 py-0.5 rounded">
                  Topic {selectedId}
                </span>
                <span className="text-slate-500 text-xs">{detail.review_count} reviews</span>
              </div>
              <p className="text-xs font-medium text-slate-500 mb-1">Label</p>
              <p className="text-slate-800 text-sm font-medium mb-3">{detail.topic_info.name}</p>

              {detail.summary ? (
                <>
                  <p className="text-xs font-medium text-slate-500 mb-1">BART Summary</p>
                  <p className="text-slate-700 text-sm leading-relaxed bg-slate-50 rounded-lg p-3 border-l-4 border-indigo-400">
                    {detail.summary}
                  </p>
                </>
              ) : (
                <p className="text-slate-400 text-sm">Summary not available for this topic.</p>
              )}
            </div>
          </div>

          {/* Sample reviews */}
          <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
            <h2 className="text-sm font-semibold text-slate-700 mb-3">Sample Reviews</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-left">
                    {['Product', 'Review', 'Sentiment', 'Rating'].map(h => (
                      <th key={h} className="text-slate-500 font-semibold uppercase tracking-wide pb-2 pr-4">
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {detail.sample_reviews.map(r => (
                    <tr key={r.review_id}>
                      <td className="py-2 pr-4 align-top">
                        <p className="font-medium text-slate-800">{r.product_name}</p>
                        <p className="text-slate-400">{r.brand}</p>
                      </td>
                      <td className="py-2 pr-4 align-top max-w-sm">
                        <p className="text-slate-600 line-clamp-2">{r.review_text}</p>
                      </td>
                      <td className="py-2 pr-4 align-top">
                        <span
                          className={`px-2 py-0.5 rounded-full text-xs font-medium ${SENT_BADGE[r.sentiment_label]}`}
                        >
                          {r.sentiment_label}
                        </span>
                      </td>
                      <td className="py-2 align-top text-slate-700 font-medium">{r.rating} ★</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
