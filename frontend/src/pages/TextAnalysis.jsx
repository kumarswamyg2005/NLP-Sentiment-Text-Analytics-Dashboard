import { useState } from 'react'
import createPlotlyComponent from 'react-plotly.js/factory'
import Plotly from 'plotly.js-dist-min'
import { Search } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import { analyzeText } from '../api'

const Plot = createPlotlyComponent(Plotly)

const SC = { positive: '#22c55e', neutral: '#64748b', negative: '#ef4444' }

const ENTITY_STYLE = {
  ORG: 'bg-indigo-100 text-indigo-800',
  PRODUCT: 'bg-emerald-100 text-emerald-800',
  PERSON: 'bg-amber-100 text-amber-800',
  GPE: 'bg-blue-100 text-blue-800',
  LOC: 'bg-teal-100 text-teal-800',
  WORK_OF_ART: 'bg-purple-100 text-purple-800',
  NORP: 'bg-rose-100 text-rose-800',
}

const EXAMPLES = [
  "I absolutely love my iPhone 15 Pro! The camera quality is phenomenal and the battery life lasts all day. Apple has really outdone themselves this time. Best smartphone I have ever owned.",
  "The Sony WH-1000XM5 headphones are decent but not worth the premium. Noise cancellation works okay, but I've had persistent Bluetooth connectivity issues. Bose QuietComfort still has the edge in comfort and reliability.",
  "Deeply disappointed with the Dell XPS 15. The fan noise is unbearable during even light workloads and thermal throttling makes professional tasks impossible. Customer support was completely unhelpful when I raised the issue.",
]

export default function TextAnalysis() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleAnalyze() {
    if (!text.trim()) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const data = await analyzeText(text)
      setResult(data)
    } catch (e) {
      setError(e.response?.data?.detail ?? e.message)
    } finally {
      setLoading(false)
    }
  }

  function handleKey(e) {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleAnalyze()
  }

  const entityGroups = result
    ? result.entities.reduce((acc, e) => {
        acc[e.type] = acc[e.type] || []
        acc[e.type].push(e.text)
        return acc
      }, {})
    : {}

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold text-slate-800">Live Text Analysis</h1>

      {/* Input card */}
      <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
        <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wide mb-2">
          Enter text to analyze
        </label>
        <textarea
          value={text}
          onChange={e => setText(e.target.value)}
          onKeyDown={handleKey}
          rows={5}
          className="w-full p-3 border border-slate-300 rounded-lg text-sm text-slate-800 resize-none focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent placeholder-slate-400"
          placeholder="Paste a product review or any text here… (⌘+Enter to analyze)"
        />
        <div className="flex items-center justify-between mt-3">
          <div className="flex items-center gap-3">
            <span className="text-xs text-slate-400">Try an example:</span>
            {EXAMPLES.map((ex, i) => (
              <button
                key={i}
                onClick={() => setText(ex)}
                className="text-xs text-indigo-600 hover:text-indigo-800 underline underline-offset-2"
              >
                #{i + 1}
              </button>
            ))}
          </div>
          <button
            onClick={handleAnalyze}
            disabled={loading || !text.trim()}
            className="flex items-center gap-2 bg-indigo-600 text-white px-5 py-2 rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            <Search size={13} />
            Analyze
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 text-sm">
          {error}
        </div>
      )}

      {loading && <LoadingSpinner message="Running NLP pipeline… this may take a moment on first run." />}

      {result && !loading && (
        <div className="space-y-5">
          {/* Sentiment + Entities */}
          <div className="grid grid-cols-2 gap-5">
            {/* Sentiment gauge */}
            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
              <h2 className="text-sm font-semibold text-slate-700 mb-2">Sentiment Analysis</h2>
              <Plot
                data={[
                  {
                    type: 'indicator',
                    mode: 'gauge+number',
                    value: parseFloat((result.sentiment.score * 100).toFixed(1)),
                    title: {
                      text: result.sentiment.label.toUpperCase(),
                      font: { size: 15, color: SC[result.sentiment.label] },
                    },
                    number: { suffix: '%', font: { size: 26, color: '#1e293b' } },
                    gauge: {
                      axis: { range: [0, 100], tickcolor: '#94a3b8' },
                      bar: { color: SC[result.sentiment.label], thickness: 0.25 },
                      bgcolor: 'white',
                      borderwidth: 0,
                      steps: [
                        { range: [0, 50], color: '#f8fafc' },
                        { range: [50, 100], color: '#f1f5f9' },
                      ],
                    },
                  },
                ]}
                layout={{
                  paper_bgcolor: 'transparent',
                  height: 210,
                  margin: { t: 20, r: 20, b: 10, l: 20 },
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            </div>

            {/* Named entities */}
            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
              <h2 className="text-sm font-semibold text-slate-700 mb-3">Named Entities</h2>
              {Object.keys(entityGroups).length === 0 ? (
                <p className="text-slate-400 text-sm">No entities detected in this text.</p>
              ) : (
                <div className="space-y-3 overflow-y-auto max-h-52">
                  {Object.entries(entityGroups).map(([type, texts]) => (
                    <div key={type}>
                      <p className="text-xs font-semibold text-slate-500 mb-1.5">{type}</p>
                      <div className="flex flex-wrap gap-1.5">
                        {[...new Set(texts)].map((t, i) => (
                          <span
                            key={i}
                            className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                              ENTITY_STYLE[type] ?? 'bg-slate-100 text-slate-700'
                            }`}
                          >
                            {t}
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Keywords */}
          <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
            <h2 className="text-sm font-semibold text-slate-700 mb-2">Keywords & Keyphrases</h2>
            {result.keywords.length === 0 ? (
              <p className="text-slate-400 text-sm">No keywords extracted.</p>
            ) : (
              <Plot
                data={[
                  {
                    type: 'bar',
                    orientation: 'h',
                    x: result.keywords.map(k => k.score),
                    y: result.keywords.map(k => k.keyword),
                    marker: { color: '#6366f1', opacity: 0.82 },
                    text: result.keywords.map(k => k.score.toFixed(3)),
                    textposition: 'outside',
                    hovertemplate: '<b>%{y}</b><br>Score: %{x:.3f}<extra></extra>',
                  },
                ]}
                layout={{
                  paper_bgcolor: 'transparent',
                  plot_bgcolor: 'transparent',
                  font: { family: 'Inter, sans-serif', color: '#334155', size: 11 },
                  height: 260,
                  margin: { t: 10, r: 60, b: 36, l: 140 },
                  yaxis: { autorange: 'reversed' },
                  xaxis: { title: 'Relevance Score', range: [0, 1.05] },
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            )}
          </div>

          {/* Summary */}
          {result.summary && (
            <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-200">
              <h2 className="text-sm font-semibold text-slate-700 mb-3">Abstractive Summary</h2>
              <p className="text-slate-700 text-sm leading-relaxed bg-slate-50 rounded-lg p-4 border-l-4 border-indigo-400">
                {result.summary}
              </p>
              <p className="text-slate-400 text-xs mt-2">Generated by facebook/bart-large-cnn</p>
            </div>
          )}

          {!result.summary && (
            <p className="text-slate-400 text-xs text-center">
              Summary is generated for texts with 50+ words.
            </p>
          )}
        </div>
      )}
    </div>
  )
}
