import api from './api'

const softwareService = {
  /**
   * Get curated software catalog
   */
  async getCatalog(params = {}) {
    const response = await api.get('/software', { params })
    return response.data
  },

  /**
   * Get software by ID
   */
  async getSoftware(id) {
    const response = await api.get(`/software/${id}`)
    return response.data
  },

  /**
   * Search software
   */
  async searchSoftware(query, params = {}) {
    const response = await api.get('/software/search', {
      params: {
        q: query,
        ...params
      }
    })
    return response.data
  },

  /**
   * Get software categories
   */
  async getCategories() {
    const response = await api.get('/software/categories')
    return response.data
  },

  /**
   * Get user's custom software
   */
  async getCustomSoftware() {
    const response = await api.get('/software/custom')
    return response.data
  },

  /**
   * Create custom software
   */
  async createCustomSoftware(data) {
    const response = await api.post('/software/custom', data)
    return response.data
  },

  /**
   * Update custom software
   */
  async updateCustomSoftware(id, data) {
    const response = await api.put(`/software/custom/${id}`, data)
    return response.data
  },

  /**
   * Delete custom software
   */
  async deleteCustomSoftware(id) {
    const response = await api.delete(`/software/custom/${id}`)
    return response.data
  },

  /**
   * Get installation methods for software
   */
  async getInstallationMethods(softwareId) {
    const response = await api.get(`/software/${softwareId}/methods`)
    return response.data
  }
}

export default softwareService
