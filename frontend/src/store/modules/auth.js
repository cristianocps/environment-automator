import authService from '@/services/authService'

const state = {
  user: null,
  accessToken: localStorage.getItem('accessToken') || null,
  refreshToken: localStorage.getItem('refreshToken') || null,
  isLoading: false,
  error: null
}

const getters = {
  isAuthenticated: state => !!state.accessToken,
  currentUser: state => state.user,
  isLoading: state => state.isLoading,
  error: state => state.error
}

const mutations = {
  SET_USER(state, user) {
    state.user = user
  },
  SET_TOKENS(state, { accessToken, refreshToken }) {
    state.accessToken = accessToken
    state.refreshToken = refreshToken
    if (accessToken) {
      localStorage.setItem('accessToken', accessToken)
    }
    if (refreshToken) {
      localStorage.setItem('refreshToken', refreshToken)
    }
  },
  CLEAR_AUTH(state) {
    state.user = null
    state.accessToken = null
    state.refreshToken = null
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
  },
  SET_LOADING(state, isLoading) {
    state.isLoading = isLoading
  },
  SET_ERROR(state, error) {
    state.error = error
  }
}

const actions = {
  async fetchUser({ commit }) {
    try {
      commit('SET_LOADING', true)
      const user = await authService.getCurrentUser()
      commit('SET_USER', user)
      commit('SET_ERROR', null)
    } catch (error) {
      commit('SET_ERROR', error.message)
      commit('CLEAR_AUTH')
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async logout({ commit }) {
    try {
      await authService.logout()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      commit('CLEAR_AUTH')
    }
  },

  setTokens({ commit }, tokens) {
    commit('SET_TOKENS', tokens)
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}
