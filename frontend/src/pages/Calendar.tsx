import { useEffect, useState } from 'react'
import { useChannelStore } from '../hooks/useChannel'
import { calendarAPI } from '../services/api'
import { CalendarItem } from '../types'
import { PlusIcon } from '@heroicons/react/24/outline'

export default function Calendar() {
  const { selectedChannel } = useChannelStore()
  const [items, setItems] = useState<CalendarItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (selectedChannel) {
      loadCalendar()
    }
  }, [selectedChannel])

  const loadCalendar = async () => {
    if (!selectedChannel) return
    setLoading(true)
    try {
      const response = await calendarAPI.list(selectedChannel.id)
      setItems(response.data)
    } catch (error) {
      console.error('Failed to load calendar:', error)
    }
    setLoading(false)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  // Group items by date
  const groupedItems = items.reduce((acc, item) => {
    const date = item.scheduled_date || 'Unscheduled'
    if (!acc[date]) acc[date] = []
    acc[date].push(item)
    return acc
  }, {} as Record<string, CalendarItem[]>)

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Content Calendar</h1>
          <p className="text-gray-600">
            Plan and schedule your content
          </p>
        </div>
        <button className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
          <PlusIcon className="w-5 h-5 mr-2" />
          Add Content
        </button>
      </div>

      {items.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg">
          <CalendarIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No Content Scheduled</h3>
          <p className="text-gray-600 mb-4">
            Start planning your content calendar
          </p>
        </div>
      ) : (
        <div className="space-y-6">
          {Object.entries(groupedItems).sort().map(([date, dateItems]) => (
            <div key={date} className="bg-white rounded-lg p-6 shadow-sm">
              <h3 className="font-semibold text-lg mb-4">
                {date === 'Unscheduled' ? date : new Date(date).toLocaleDateString('en-US', {
                  weekday: 'long',
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric'
                })}
              </h3>
              <div className="space-y-3">
                {dateItems.map((item) => (
                  <div
                    key={item.id}
                    className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
                  >
                    <div>
                      <h4 className="font-medium">{item.title}</h4>
                      <div className="flex gap-3 text-sm text-gray-500 mt-1">
                        {item.scheduled_time && <span>{item.scheduled_time}</span>}
                        {item.content_type && <span>{item.content_type}</span>}
                        {item.platform && <span>{item.platform}</span>}
                      </div>
                    </div>
                    <span className={`px-2 py-1 text-xs rounded ${
                      item.status === 'published' ? 'bg-green-100 text-green-700' :
                      item.status === 'ready' ? 'bg-blue-100 text-blue-700' :
                      item.status === 'in_progress' ? 'bg-yellow-100 text-yellow-700' :
                      'bg-gray-100 text-gray-700'
                    }`}>
                      {item.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function CalendarIcon({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
    </svg>
  )
}
