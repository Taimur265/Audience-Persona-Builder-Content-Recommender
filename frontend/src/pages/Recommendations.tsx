import { useEffect, useState } from 'react'
import { useChannelStore } from '../hooks/useChannel'
import { recommendationsAPI } from '../services/api'
import { Recommendation } from '../types'
import { SparklesIcon, CheckIcon, XMarkIcon, CalendarIcon } from '@heroicons/react/24/outline'

export default function Recommendations() {
  const { selectedChannel } = useChannelStore()
  const [recommendations, setRecommendations] = useState<Recommendation[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    if (selectedChannel) {
      loadRecommendations()
    }
  }, [selectedChannel])

  const loadRecommendations = async () => {
    if (!selectedChannel) return
    setLoading(true)
    try {
      const response = await recommendationsAPI.list(selectedChannel.id)
      setRecommendations(response.data)
    } catch (error) {
      console.error('Failed to load recommendations:', error)
    }
    setLoading(false)
  }

  const generateRecommendations = async () => {
    if (!selectedChannel) return
    setGenerating(true)
    try {
      const response = await recommendationsAPI.generate(selectedChannel.id, 10)
      setRecommendations(response.data)
    } catch (error) {
      console.error('Failed to generate recommendations:', error)
    }
    setGenerating(false)
  }

  const updateStatus = async (recId: string, status: string) => {
    if (!selectedChannel) return
    try {
      await recommendationsAPI.update(selectedChannel.id, recId, { status })
      setRecommendations(recs =>
        recs.map(r => r.id === recId ? { ...r, status } : r)
      )
    } catch (error) {
      console.error('Failed to update recommendation:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Content Recommendations</h1>
          <p className="text-gray-600">
            AI-generated content ideas tailored to your audience
          </p>
        </div>
        <button
          onClick={generateRecommendations}
          disabled={generating}
          className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {generating ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Generating...
            </>
          ) : (
            <>
              <SparklesIcon className="w-5 h-5 mr-2" />
              Generate Ideas
            </>
          )}
        </button>
      </div>

      {recommendations.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg">
          <SparklesIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No Recommendations Yet</h3>
          <p className="text-gray-600 mb-4">
            Generate content ideas based on your audience and trends
          </p>
          <button
            onClick={generateRecommendations}
            disabled={generating}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Generate Now
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {recommendations.map((rec) => (
            <div
              key={rec.id}
              className={`bg-white rounded-lg p-6 shadow-sm border-l-4 ${
                rec.status === 'completed' ? 'border-green-500' :
                rec.status === 'dismissed' ? 'border-gray-300' :
                'border-blue-500'
              }`}
            >
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <h3 className="font-semibold text-lg">{rec.title}</h3>
                    <span className={`px-2 py-1 text-xs rounded ${
                      rec.status === 'completed' ? 'bg-green-100 text-green-700' :
                      rec.status === 'dismissed' ? 'bg-gray-100 text-gray-700' :
                      'bg-blue-100 text-blue-700'
                    }`}>
                      {rec.status}
                    </span>
                  </div>
                  <p className="text-gray-600 mb-3">{rec.description}</p>

                  <div className="flex flex-wrap gap-4 text-sm text-gray-500">
                    {rec.suggested_format && (
                      <span>Format: <strong>{rec.suggested_format}</strong></span>
                    )}
                    {rec.suggested_length_minutes && (
                      <span>Length: <strong>{rec.suggested_length_minutes} min</strong></span>
                    )}
                    {rec.priority_score && (
                      <span>Priority: <strong>{rec.priority_score}</strong></span>
                    )}
                  </div>

                  {rec.reasoning && (
                    <p className="mt-3 text-sm text-gray-500 italic">
                      {rec.reasoning}
                    </p>
                  )}

                  {rec.expected_performance && (
                    <div className="mt-3 flex gap-4 text-sm">
                      <span className="text-green-600">
                        Est. views: {rec.expected_performance.estimated_views?.toLocaleString()}
                      </span>
                      <span className="text-blue-600">
                        Est. engagement: {rec.expected_performance.engagement_rate}%
                      </span>
                    </div>
                  )}
                </div>

                <div className="flex gap-2 ml-4">
                  <button
                    onClick={() => updateStatus(rec.id, 'completed')}
                    className="p-2 text-green-600 hover:bg-green-50 rounded"
                    title="Mark as completed"
                  >
                    <CheckIcon className="w-5 h-5" />
                  </button>
                  <button
                    onClick={() => updateStatus(rec.id, 'scheduled')}
                    className="p-2 text-blue-600 hover:bg-blue-50 rounded"
                    title="Schedule"
                  >
                    <CalendarIcon className="w-5 h-5" />
                  </button>
                  <button
                    onClick={() => updateStatus(rec.id, 'dismissed')}
                    className="p-2 text-gray-400 hover:bg-gray-50 rounded"
                    title="Dismiss"
                  >
                    <XMarkIcon className="w-5 h-5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
