/**
 * Configuration API service
 */
import apiClient from './apiClient'

export default {
  /**
   * List user's configurations
   */
  async listConfigurations(params = {}) {
    const { page = 1, per_page = 20 } = params
    const response = await apiClient.get('/configurations', {
      params: { page, per_page }
    })
    return response.data
  },

  /**
   * Get configuration details
   */
  async getConfiguration(configId) {
    const response = await apiClient.get(`/configurations/${configId}`)
    return response.data
  },

  /**
   * Create new configuration
   */
  async createConfiguration(data) {
    const response = await apiClient.post('/configurations', data)
    return response.data
  },

  /**
   * Update configuration
   */
  async updateConfiguration(configId, data) {
    const response = await apiClient.put(`/configurations/${configId}`, data)
    return response.data
  },

  /**
   * Delete configuration
   */
  async deleteConfiguration(configId) {
    await apiClient.delete(`/configurations/${configId}`)
  },

  /**
   * Clone configuration
   */
  async cloneConfiguration(configId, data) {
    const response = await apiClient.post(`/configurations/${configId}/clone`, data)
    return response.data
  },

  /**
   * Get configuration token
   */
  async getToken(configId) {
    const response = await apiClient.get(`/configurations/${configId}/token`)
    return response.data
  },

  /**
   * Regenerate configuration token
   */
  async regenerateToken(configId) {
    const response = await apiClient.post(`/configurations/${configId}/token/regenerate`)
    return response.data
  },

  /**
   * List software in configuration
   */
  async listSoftware(configId) {
    const response = await apiClient.get(`/configurations/${configId}/software`)
    return response.data
  },

  /**
   * Add software to configuration
   */
  async addSoftware(configId, data) {
    const response = await apiClient.post(`/configurations/${configId}/software`, data)
    return response.data
  },

  /**
   * Remove software from configuration
   */
  async removeSoftware(configId, softwareId) {
    await apiClient.delete(`/configurations/${configId}/software/${softwareId}`)
  },

  /**
   * Update software installation order
   */
  async updateSoftwareOrder(configId, softwareItems) {
    const response = await apiClient.put(`/configurations/${configId}/software/order`, {
      software_items: softwareItems
    })
    return response.data
  }
}
