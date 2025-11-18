import { useEffect, useState } from 'react'
import { useChannelStore } from '../hooks/useChannel'
import { analyticsAPI, channelsAPI } from '../services/api'
import { AnalyticsOverview } from '../types'
import {
  EyeIcon,
  ClockIcon,
  UserGroupIcon,
  HeartIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
} from '@heroicons/react/24/outline'

export default function Dashboard() {
  const { selectedChannel, channels } = useChannelStore()
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (selectedChannel) {
      loadAnalytics()
    }
  }, [selectedChannel])

  const loadAnalytics = async () => {
    if (!selectedChannel) return
    setLoading(true)
    try {
      const response = await analyticsAPI.overview(selectedChannel.id)
      setAnalytics(response.data)
    } catch (error) {
      console.error('Failed to load analytics:', error)
    }
    setLoading(false)
  }

  const connectYouTube = async () => {
    try {
      const response = await channelsAPI.connectYouTube()
      window.location.href = response.data.auth_url
    } catch (error) {
      console.error('Failed to connect YouTube:', error)
    }
  }

  if (channels.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">
          Connect Your First Channel
        </h2>
        <p className="text-gray-600 mb-8">
          Get started by connecting your YouTube or TikTok channel
        </p>
        <div className="flex space-x-4">
          <button
            onClick={connectYouTube}
            className="px-6 py-3 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700"
          >
            Connect YouTube
          </button>
          <button
            onClick={() => {}}
            className="px-6 py-3 bg-black text-white rounded-lg font-medium hover:bg-gray-800"
          >
            Connect TikTok
          </button>
        </div>
      </div>
    )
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
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">
          Overview of {selectedChannel?.channel_name || 'your channel'}
        </p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard
          title="Total Views"
          value={analytics?.total_views.toLocaleString() || '0'}
          change={analytics?.views_change_percent || 0}
          icon={EyeIcon}
        />
        <MetricCard
          title="Watch Time"
          value={`${analytics?.total_watch_time_hours.toLocaleString() || '0'}h`}
          change={analytics?.watch_time_change_percent || 0}
          icon={ClockIcon}
        />
        <MetricCard
          title="Subscribers"
          value={analytics?.total_subscribers.toLocaleString() || '0'}
          change={analytics?.subscriber_change || 0}
          icon={UserGroupIcon}
        />
        <MetricCard
          title="Engagement"
          value={`${analytics?.engagement_rate.toFixed(1) || '0'}%`}
          change={analytics?.engagement_change_percent || 0}
          icon={HeartIcon}
        />
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <QuickAction
            title="Generate Personas"
            description="Create audience personas"
            href="/personas"
          />
          <QuickAction
            title="Get Recommendations"
            description="Content ideas for you"
            href="/recommendations"
          />
          <QuickAction
            title="Plan Content"
            description="Schedule your content"
            href="/calendar"
          />
          <QuickAction
            title="Analyze Competitors"
            description="Track competition"
            href="/competitors"
          />
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-lg p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Channel Info</h2>
        <div className="space-y-3">
          <div className="flex justify-between">
            <span className="text-gray-600">Platform</span>
            <span className="font-medium capitalize">{selectedChannel?.platform}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Channel ID</span>
            <span className="font-medium">{selectedChannel?.platform_channel_id}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Last Synced</span>
            <span className="font-medium">
              {selectedChannel?.last_synced_at
                ? new Date(selectedChannel.last_synced_at).toLocaleDateString()
                : 'Never'}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Top Traffic Source</span>
            <span className="font-medium">{analytics?.top_traffic_source || 'N/A'}</span>
          </div>
        </div>
      </div>
    </div>
  )
}

function MetricCard({
  title,
  value,
  change,
  icon: Icon,
}: {
  title: string
  value: string
  change: number
  icon: any
}) {
  const isPositive = change >= 0

  return (
    <div className="bg-white rounded-lg p-6 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <span className="text-gray-600 text-sm">{title}</span>
        <Icon className="w-5 h-5 text-gray-400" />
      </div>
      <div className="flex items-end justify-between">
        <span className="text-2xl font-bold">{value}</span>
        <div className={`flex items-center text-sm ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
          {isPositive ? (
            <ArrowTrendingUpIcon className="w-4 h-4 mr-1" />
          ) : (
            <ArrowTrendingDownIcon className="w-4 h-4 mr-1" />
          )}
          {Math.abs(change).toFixed(1)}%
        </div>
      </div>
    </div>
  )
}

function QuickAction({
  title,
  description,
  href,
}: {
  title: string
  description: string
  href: string
}) {
  return (
    <a
      href={href}
      className="p-4 border border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors"
    >
      <h3 className="font-medium text-gray-900">{title}</h3>
      <p className="text-sm text-gray-600">{description}</p>
    </a>
  )
}
