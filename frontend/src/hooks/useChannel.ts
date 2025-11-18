import { create } from 'zustand'
import { channelsAPI } from '../services/api'
import { Channel } from '../types'

interface ChannelState {
  channels: Channel[]
  selectedChannel: Channel | null
  isLoading: boolean
  error: string | null
  fetchChannels: () => Promise<void>
  selectChannel: (channel: Channel) => void
  disconnectChannel: (channelId: string) => Promise<void>
  syncChannel: (channelId: string) => Promise<void>
}

export const useChannelStore = create<ChannelState>((set, get) => ({
  channels: [],
  selectedChannel: null,
  isLoading: false,
  error: null,

  fetchChannels: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await channelsAPI.list()
      const channels = response.data
      set({
        channels,
        isLoading: false,
        selectedChannel: get().selectedChannel || channels[0] || null
      })
    } catch (error: any) {
      set({ error: error.message, isLoading: false })
    }
  },

  selectChannel: (channel: Channel) => {
    set({ selectedChannel: channel })
  },

  disconnectChannel: async (channelId: string) => {
    try {
      await channelsAPI.disconnect(channelId)
      const channels = get().channels.filter(c => c.id !== channelId)
      set({
        channels,
        selectedChannel: channels[0] || null
      })
    } catch (error: any) {
      set({ error: error.message })
    }
  },

  syncChannel: async (channelId: string) => {
    try {
      await channelsAPI.sync(channelId)
    } catch (error: any) {
      set({ error: error.message })
    }
  },
}))
