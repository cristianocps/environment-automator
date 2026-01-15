import installationService from '@/services/installationService'

const state = {
  installations: [],
  currentSession: null,
  isLoading: false,
  error: null
}

const getters = {
  installations: state => state.installations,
  currentSession: state => state.currentSession,
  isLoading: state => state.isLoading,
  error: state => state.error
}

const mutations = {
  SET_INSTALLATIONS(state, installations) {
    state.installations = installations
  },
  SET_CURRENT_SESSION(state, session) {
    state.currentSession = session
  },
  SET_LOADING(state, isLoading) {
    state.isLoading = isLoading
  },
  SET_ERROR(state, error) {
    state.error = error
  }
}

const actions = {
  async fetchInstallations({ commit }) {
    try {
      commit('SET_LOADING', true)
      const installations = await installationService.getInstallations()
      commit('SET_INSTALLATIONS', installations)
      commit('SET_ERROR', null)
    } catch (error) {
      commit('SET_ERROR', error.message)
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchSession({ commit }, sessionId) {
    try {
      commit('SET_LOADING', true)
      const session = await installationService.getSession(sessionId)
      commit('SET_CURRENT_SESSION', session)
      commit('SET_ERROR', null)
    } catch (error) {
      commit('SET_ERROR', error.message)
    } finally {
      commit('SET_LOADING', false)
    }
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}
