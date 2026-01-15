import configService from '@/services/configService'

const state = {
  configurations: [],
  currentConfiguration: null,
  isLoading: false,
  error: null
}

const getters = {
  configurations: state => state.configurations,
  currentConfiguration: state => state.currentConfiguration,
  isLoading: state => state.isLoading,
  error: state => state.error
}

const mutations = {
  SET_CONFIGURATIONS(state, configurations) {
    state.configurations = configurations
  },
  SET_CURRENT_CONFIGURATION(state, configuration) {
    state.currentConfiguration = configuration
  },
  SET_LOADING(state, isLoading) {
    state.isLoading = isLoading
  },
  SET_ERROR(state, error) {
    state.error = error
  }
}

const actions = {
  async fetchConfigurations({ commit }) {
    try {
      commit('SET_LOADING', true)
      const configurations = await configService.getConfigurations()
      commit('SET_CONFIGURATIONS', configurations)
      commit('SET_ERROR', null)
    } catch (error) {
      commit('SET_ERROR', error.message)
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchConfiguration({ commit }, id) {
    try {
      commit('SET_LOADING', true)
      const configuration = await configService.getConfiguration(id)
      commit('SET_CURRENT_CONFIGURATION', configuration)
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
