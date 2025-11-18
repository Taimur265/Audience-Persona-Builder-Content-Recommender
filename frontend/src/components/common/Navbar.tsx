import { useAuthStore } from '../../hooks/useAuth'
import { useChannelStore } from '../../hooks/useChannel'
import { ArrowRightOnRectangleIcon } from '@heroicons/react/24/outline'

export default function Navbar() {
  const { user, logout } = useAuthStore()
  const { channels, selectedChannel, selectChannel } = useChannelStore()

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          {channels.length > 0 && (
            <select
              value={selectedChannel?.id || ''}
              onChange={(e) => {
                const channel = channels.find(c => c.id === e.target.value)
                if (channel) selectChannel(channel)
              }}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {channels.map((channel) => (
                <option key={channel.id} value={channel.id}>
                  {channel.channel_name || channel.platform_channel_id} ({channel.platform})
                </option>
              ))}
            </select>
          )}
        </div>

        <div className="flex items-center space-x-4">
          <span className="text-sm text-gray-600">
            {user?.email}
          </span>
          <span className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded">
            {user?.subscription_tier}
          </span>
          <button
            onClick={logout}
            className="p-2 text-gray-400 hover:text-gray-600"
          >
            <ArrowRightOnRectangleIcon className="w-5 h-5" />
          </button>
        </div>
      </div>
    </header>
  )
}
