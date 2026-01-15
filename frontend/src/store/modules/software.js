import softwareService from '@/services/softwareService'

const state = {
  catalog: [],
  customSoftware: [],
  selectedSoftware: null,
  isLoading: false,
  error: null
}

const getters = {
  catalog: state => state.catalog,
  customSoftware: state => state.customSoftware,
  allSoftware: state => [...state.catalog, ...state.customSoftware],
  selectedSoftware: state => state.selectedSoftware,
  isLoading: state => state.isLoading,
  error: state => state.error
}

const mutations = {
  SET_CATALOG(state, catalog) {
    state.catalog = catalog
  },
  SET_CUSTOM_SOFTWARE(state, software) {
    state.customSoftware = software
  },
  SET_SELECTED_SOFTWARE(state, software) {
    state.selectedSoftware = software
  },
  SET_LOADING(state, isLoading) {
    state.isLoading = isLoading
  },
  SET_ERROR(state, error) {
    state.error = error
  }
}

const actions = {
  async fetchCatalog({ commit }) {
    try {
      commit('SET_LOADING', true)
      const catalog = await softwareService.getCatalog()
      commit('SET_CATALOG', catalog)
      commit('SET_ERROR', null)
    } catch (error) {
      commit('SET_ERROR', error.message)
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchCustomSoftware({ commit }) {
    try {
      commit('SET_LOADING', true)
      const software = await softwareService.getCustomSoftware()
      commit('SET_CUSTOM_SOFTWARE', software)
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
