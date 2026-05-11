import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Overview from './pages/Overview'
import TextAnalysis from './pages/TextAnalysis'
import TopicExplorer from './pages/TopicExplorer'
import EntityMap from './pages/EntityMap'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/overview" replace />} />
          <Route path="overview" element={<Overview />} />
          <Route path="analysis" element={<TextAnalysis />} />
          <Route path="topics" element={<TopicExplorer />} />
          <Route path="entities" element={<EntityMap />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
