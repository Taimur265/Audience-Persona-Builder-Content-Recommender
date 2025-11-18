import { useEffect, useState } from 'react'
import { useChannelStore } from '../hooks/useChannel'
import { analyticsAPI } from '../services/api'
import { Demographics } from '../types'

export default function Analytics() {
  const { selectedChannel } = useChannelStore()
  const [demographics, setDemographics] = useState<Demographics | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (selectedChannel) {
      loadDemographics()
    }
  }, [selectedChannel])

  const loadDemographics = async () => {
    if (!selectedChannel) return
    setLoading(true)
    try {
      const response = await analyticsAPI.demographics(selectedChannel.id)
      setDemographics(response.data)
    } catch (error) {
      console.error('Failed to load demographics:', error)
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

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-600">
          Detailed audience insights and demographics
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Age Distribution */}
        <div className="bg-white rounded-lg p-6 shadow-sm">
          <h3 className="font-semibold mb-4">Age Distribution</h3>
          <div className="space-y-3">
            {demographics && Object.entries(demographics.age_breakdown).map(([age, percent]) => (
              <div key={age}>
                <div className="flex justify-between text-sm mb-1">
                  <span>{age}</span>
                  <span>{percent.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-blue-500 h-2 rounded-full"
                    style={{ width: `${percent}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Gender Distribution */}
        <div className="bg-white rounded-lg p-6 shadow-sm">
          <h3 className="font-semibold mb-4">Gender Distribution</h3>
          <div className="space-y-3">
            {demographics && Object.entries(demographics.gender_breakdown).map(([gender, percent]) => (
              <div key={gender}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="capitalize">{gender}</span>
                  <span>{percent.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      gender === 'male' ? 'bg-blue-500' :
                      gender === 'female' ? 'bg-pink-500' : 'bg-purple-500'
                    }`}
                    style={{ width: `${percent}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Geography */}
        <div className="bg-white rounded-lg p-6 shadow-sm">
          <h3 className="font-semibold mb-4">Top Countries</h3>
          <div className="space-y-3">
            {demographics && Object.entries(demographics.geography_breakdown)
              .sort(([,a], [,b]) => b - a)
              .slice(0, 5)
              .map(([country, percent]) => (
                <div key={country}>
                  <div className="flex justify-between text-sm mb-1">
                    <span>{country}</span>
                    <span>{percent.toFixed(1)}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-green-500 h-2 rounded-full"
                      style={{ width: `${percent}%` }}
                    />
                  </div>
                </div>
              ))}
          </div>
        </div>

        {/* Devices */}
        <div className="bg-white rounded-lg p-6 shadow-sm">
          <h3 className="font-semibold mb-4">Device Distribution</h3>
          <div className="space-y-3">
            {demographics && Object.entries(demographics.device_breakdown).map(([device, percent]) => (
              <div key={device}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="capitalize">{device.toLowerCase()}</span>
                  <span>{percent.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-orange-500 h-2 rounded-full"
                    style={{ width: `${percent}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Key Insights */}
      {demographics && (
        <div className="bg-white rounded-lg p-6 shadow-sm">
          <h3 className="font-semibold mb-4">Key Insights</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-gray-500">Primary Age Group</p>
              <p className="font-semibold">{demographics.primary_age_group}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Primary Gender</p>
              <p className="font-semibold capitalize">{demographics.primary_gender}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Top Country</p>
              <p className="font-semibold">{demographics.top_countries[0]}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Primary Device</p>
              <p className="font-semibold capitalize">{demographics.primary_device.toLowerCase()}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
