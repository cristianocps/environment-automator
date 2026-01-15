import api from './api'

const configService = {
  /**
   * Get user's configurations
   */
  async getConfigurations() {
    const response = await api.get('/configurations')
    return response.data
  },

  /**
   * Get configuration by ID
   */
  async getConfiguration(id) {
    const response = await api.get(`/configurations/${id}`)
    return response.data
  },

  /**
   * Create new configuration
   */
  async createConfiguration(data) {
    const response = await api.post('/configurations', data)
    return response.data
  },

  /**
   * Update configuration
   */
  async updateConfiguration(id, data) {
    const response = await api.put(`/configurations/${id}`, data)
    return response.data
  },

  /**
   * Delete configuration
   */
  async deleteConfiguration(id) {
    const response = await api.delete(`/configurations/${id}`)
    return response.data
  },

  /**
   * Clone configuration
   */
  async cloneConfiguration(id) {
    const response = await api.post(`/configurations/${id}/clone`)
    return response.data
  },

  /**
   * Regenerate configuration token
   */
  async regenerateToken(id) {
    const response = await api.post(`/configurations/${id}/token/regenerate`)
    return response.data
  },

  /**
   * Add software to configuration
   */
  async addSoftware(configId, softwareId, data = {}) {
    const response = await api.post(`/configurations/${configId}/software`, {
      software_id: softwareId,
      ...data
    })
    return response.data
  },

  /**
   * Remove software from configuration
   */
  async removeSoftware(configId, softwareId) {
    const response = await api.delete(`/configurations/${configId}/software/${softwareId}`)
    return response.data
  }
}

export default configService
