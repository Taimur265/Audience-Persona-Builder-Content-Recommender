import { useAuthStore } from '../hooks/useAuth'
import { useChannelStore } from '../hooks/useChannel'
import { channelsAPI } from '../services/api'

export default function Settings() {
  const { user } = useAuthStore()
  const { channels, disconnectChannel } = useChannelStore()

  const connectYouTube = async () => {
    try {
      const response = await channelsAPI.connectYouTube()
      window.location.href = response.data.auth_url
    } catch (error) {
      console.error('Failed to connect YouTube:', error)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-600">
          Manage your account and connected channels
        </p>
      </div>

      {/* Account Info */}
      <div className="bg-white rounded-lg p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Account Information</h2>
        <div className="space-y-3">
          <div className="flex justify-between">
            <span className="text-gray-600">Email</span>
            <span className="font-medium">{user?.email}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Name</span>
            <span className="font-medium">{user?.full_name || 'Not set'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Subscription</span>
            <span className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded capitalize">
              {user?.subscription_tier}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Member Since</span>
            <span className="font-medium">
              {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
            </span>
          </div>
        </div>
      </div>

      {/* Connected Channels */}
      <div className="bg-white rounded-lg p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Connected Channels</h2>

        {channels.length === 0 ? (
          <p className="text-gray-600 mb-4">No channels connected yet</p>
        ) : (
          <div className="space-y-3 mb-4">
            {channels.map((channel) => (
              <div key={channel.id} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium">{channel.channel_name || channel.platform_channel_id}</p>
                  <p className="text-sm text-gray-500 capitalize">{channel.platform}</p>
                </div>
                <button
                  onClick={() => disconnectChannel(channel.id)}
                  className="px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded"
                >
                  Disconnect
                </button>
              </div>
            ))}
          </div>
        )}

        <div className="flex gap-3">
          <button
            onClick={connectYouTube}
            className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
          >
            Connect YouTube
          </button>
          <button
            onClick={() => {}}
            className="px-4 py-2 bg-black text-white rounded-lg hover:bg-gray-800"
          >
            Connect TikTok
          </button>
        </div>
      </div>

      {/* Subscription */}
      <div className="bg-white rounded-lg p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Subscription Plans</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className={`p-4 border rounded-lg ${user?.subscription_tier === 'free' ? 'border-blue-500 bg-blue-50' : 'border-gray-200'}`}>
            <h3 className="font-semibold">Free</h3>
            <p className="text-2xl font-bold mt-2">$0<span className="text-sm text-gray-500">/mo</span></p>
            <ul className="mt-4 space-y-2 text-sm text-gray-600">
              <li>1 channel</li>
              <li>3 personas</li>
              <li>5 recommendations/month</li>
            </ul>
          </div>
          <div className={`p-4 border rounded-lg ${user?.subscription_tier === 'pro' ? 'border-blue-500 bg-blue-50' : 'border-gray-200'}`}>
            <h3 className="font-semibold">Pro</h3>
            <p className="text-2xl font-bold mt-2">$29<span className="text-sm text-gray-500">/mo</span></p>
            <ul className="mt-4 space-y-2 text-sm text-gray-600">
              <li>3 channels</li>
              <li>Unlimited personas</li>
              <li>50 recommendations/month</li>
              <li>Competitor tracking</li>
            </ul>
          </div>
          <div className={`p-4 border rounded-lg ${user?.subscription_tier === 'agency' ? 'border-blue-500 bg-blue-50' : 'border-gray-200'}`}>
            <h3 className="font-semibold">Agency</h3>
            <p className="text-2xl font-bold mt-2">$99<span className="text-sm text-gray-500">/mo</span></p>
            <ul className="mt-4 space-y-2 text-sm text-gray-600">
              <li>10 channels</li>
              <li>Everything in Pro</li>
              <li>White-label reports</li>
              <li>API access</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
