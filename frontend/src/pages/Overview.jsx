import { useEffect, useState } from 'react'
import createPlotlyComponent from 'react-plotly.js/factory'
import Plotly from 'plotly.js-dist-min'
import { MessageSquare, Award, Star, TrendingUp } from 'lucide-react'
import MetricCard from '../components/MetricCard'
import LoadingSpinner, { ErrorPanel } from '../components/LoadingSpinner'
import { fetchOverview } from '../api'

const Plot = createPlotlyComponent(Plotly)

const SC = { positive: '#22c55e', neutral: '#64748b', negative: '#ef4444' }

const BASE = {
  paper_bgcolor: 'transparent',
  plot_bgcolor: 'transparent',
  font: { family: 'Inter, sans-serif', color: '#334155', size: 11 },
  margin: { t: 36, r: 16, b: 48, l: 52 },
}

export default function Overview() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchOverview()
      .then(setData)
      .catch(e => setError(e.response?.data?.detail ?? e.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner message="Loading overview data…" />
  if (error) return <ErrorPanel message={error} />

  const sentiments = ['positive', 'neutral', 'negative']

  const trendSeries = sentiments.map(s => ({
    type: 'scatter',
    mode: 'lines+markers',
    name: s[0].toUpperCase() + s.slice(1),
    x: data.sentiment_trend.filter(d => d.sentiment_label === s).map(d => d.week),
    y: data.sentiment_trend.filter(d => d.sentiment_label === s).map(d => d.count),
    line: { color: SC[s], width: 2 },
    marker: { color: SC[s], size: 4 },
  }))

  const categories = [...new Set(data.sentiment_by_category.map(d => d.category))]
  const catSeries = sentiments.map(s => ({
    type: 'bar',
    name: s[0].toUpperCase() + s.slice(1),
    x: categories,
    y: categories.map(cat => {
      const row = data.sentiment_by_category.find(
        d => d.category === cat && d.sentiment_label === s,
      )
      return row ? row.count : 0
    }),
    marker: { color: SC[s] },
  }))

  const ratingColors = data.rating_distribution.map(d =>
    d.rating >= 4 ? SC.positive : d.rating === 3 ? SC.neutral : SC.negative,
  )

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold text-slate-800">Overview</h1>

      {/* Metric cards */}
      <div className="grid grid-cols-4 gap-4">
        <MetricCard
          label="Total Reviews"
          value={data.total_reviews.toLocaleString()}
          icon={MessageSquare}
          accent="#6366f1"
        />
        <MetricCard
          label="Avg Confidence"
          value={`${(data.avg_confidence * 100).toFixed(1)}%`}
          icon={Award}
          accent="#22c55e"
        />
        <MetricCard
          label="Avg Rating"
          value={`${data.avg_rating} ★`}
          icon={Star}
          accent="#f59e0b"
        />
        <MetricCard
          label="Top Sentiment"
          value={data.top_sentiment[0].toUpperCase() + data.top_sentiment.slice(1)}
          icon={TrendingUp}
          accent={SC[data.top_sentiment]}
        />
      </div>

      {/* Row 1 */}
      <div className="grid grid-cols-2 gap-5">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
          <Plot
            data={[
              {
                type: 'pie',
                labels: data.sentiment_distribution.map(
                  d => d.sentiment[0].toUpperCase() + d.sentiment.slice(1),
                ),
                values: data.sentiment_distribution.map(d => d.count),
                marker: {
                  colors: data.sentiment_distribution.map(d => SC[d.sentiment]),
                },
                textinfo: 'label+percent',
                hovertemplate: '%{label}: %{value} reviews<extra></extra>',
                hole: 0.42,
              },
            ]}
            layout={{
              ...BASE,
              title: { text: 'Sentiment Distribution', font: { size: 13 } },
              showlegend: true,
              legend: { orientation: 'h', y: -0.2 },
              height: 320,
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%' }}
          />
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
          <Plot
            data={trendSeries}
            layout={{
              ...BASE,
              title: { text: 'Weekly Sentiment Trend', font: { size: 13 } },
              xaxis: { title: 'Week', tickangle: -30 },
              yaxis: { title: 'Count' },
              legend: { orientation: 'h', y: -0.35 },
              height: 320,
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%' }}
          />
        </div>
      </div>

      {/* Row 2 */}
      <div className="grid grid-cols-2 gap-5">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
          <Plot
            data={catSeries}
            layout={{
              ...BASE,
              title: { text: 'Sentiment by Category', font: { size: 13 } },
              barmode: 'group',
              xaxis: { tickangle: -30 },
              yaxis: { title: 'Count' },
              legend: { orientation: 'h', y: -0.38 },
              height: 320,
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%' }}
          />
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
          <Plot
            data={[
              {
                type: 'bar',
                x: data.rating_distribution.map(d => `${d.rating} ★`),
                y: data.rating_distribution.map(d => d.count),
                marker: { color: ratingColors, opacity: 0.85 },
                text: data.rating_distribution.map(d => d.count),
                textposition: 'outside',
              },
            ]}
            layout={{
              ...BASE,
              title: { text: 'Rating Distribution', font: { size: 13 } },
              xaxis: { title: 'Rating' },
              yaxis: { title: 'Count' },
              height: 320,
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%' }}
          />
        </div>
      </div>
    </div>
  )
}
