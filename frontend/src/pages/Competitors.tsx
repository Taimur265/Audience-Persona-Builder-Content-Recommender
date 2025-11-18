import { useEffect, useState } from 'react'
import { useChannelStore } from '../hooks/useChannel'
import { competitorsAPI } from '../services/api'
import { Competitor } from '../types'
import { PlusIcon, TrashIcon } from '@heroicons/react/24/outline'

export default function Competitors() {
  const { selectedChannel } = useChannelStore()
  const [competitors, setCompetitors] = useState<Competitor[]>([])
  const [loading, setLoading] = useState(true)
  const [showAddModal, setShowAddModal] = useState(false)

  useEffect(() => {
    if (selectedChannel) {
      loadCompetitors()
    }
  }, [selectedChannel])

  const loadCompetitors = async () => {
    if (!selectedChannel) return
    setLoading(true)
    try {
      const response = await competitorsAPI.list(selectedChannel.id)
      setCompetitors(response.data)
    } catch (error) {
      console.error('Failed to load competitors:', error)
    }
    setLoading(false)
  }

  const deleteCompetitor = async (competitorId: string) => {
    if (!selectedChannel) return
    try {
      await competitorsAPI.delete(selectedChannel.id, competitorId)
      setCompetitors(competitors.filter(c => c.id !== competitorId))
    } catch (error) {
      console.error('Failed to delete competitor:', error)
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
          <h1 className="text-2xl font-bold text-gray-900">Competitors</h1>
          <p className="text-gray-600">
            Track and analyze your competition
          </p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          <PlusIcon className="w-5 h-5 mr-2" />
          Add Competitor
        </button>
      </div>

      {competitors.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg">
          <UserGroupIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No Competitors Added</h3>
          <p className="text-gray-600 mb-4">
            Add competitors to track their performance and find content opportunities
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {competitors.map((competitor) => (
            <div key={competitor.id} className="bg-white rounded-lg p-6 shadow-sm">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="font-semibold">{competitor.competitor_name}</h3>
                  <p className="text-sm text-gray-500 capitalize">{competitor.competitor_platform}</p>
                </div>
                <button
                  onClick={() => deleteCompetitor(competitor.id)}
                  className="p-1 text-gray-400 hover:text-red-500"
                >
                  <TrashIcon className="w-5 h-5" />
                </button>
              </div>

              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-500">Subscribers</span>
                  <span className="font-medium">
                    {competitor.subscriber_count?.toLocaleString() || 'N/A'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Avg Views</span>
                  <span className="font-medium">
                    {competitor.avg_views_per_video?.toLocaleString() || 'N/A'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Engagement</span>
                  <span className="font-medium">
                    {competitor.engagement_rate?.toFixed(1) || 'N/A'}%
                  </span>
                </div>
              </div>

              {competitor.primary_topics && competitor.primary_topics.length > 0 && (
                <div className="mt-4 pt-4 border-t">
                  <p className="text-xs text-gray-500 mb-2">Topics</p>
                  <div className="flex flex-wrap gap-1">
                    {competitor.primary_topics.slice(0, 3).map((topic, i) => (
                      <span key={i} className="px-2 py-1 bg-gray-100 rounded text-xs">
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function UserGroupIcon({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
    </svg>
  )
}
