/**
 * Software Collection API service
 */
import apiClient from './apiClient'

export default {
  /**
   * List software collections
   */
  async listCollections(params = {}) {
    const { page = 1, per_page = 20, category = null, featured_only = false } = params
    const response = await apiClient.get('/collections', {
      params: { page, per_page, category, featured_only }
    })
    return response.data
  },

  /**
   * Get collection details
   */
  async getCollection(collectionId) {
    const response = await apiClient.get(`/collections/${collectionId}`)
    return response.data
  },

  /**
   * Create new collection
   */
  async createCollection(data) {
    const response = await apiClient.post('/collections', data)
    return response.data
  },

  /**
   * Update collection
   */
  async updateCollection(collectionId, data) {
    const response = await apiClient.put(`/collections/${collectionId}`, data)
    return response.data
  },

  /**
   * Delete collection
   */
  async deleteCollection(collectionId) {
    await apiClient.delete(`/collections/${collectionId}`)
  },

  /**
   * List software in collection
   */
  async listSoftware(collectionId) {
    const response = await apiClient.get(`/collections/${collectionId}/software`)
    return response.data
  },

  /**
   * Add software to collection
   */
  async addSoftware(collectionId, data) {
    const response = await apiClient.post(`/collections/${collectionId}/software`, data)
    return response.data
  },

  /**
   * Remove software from collection
   */
  async removeSoftware(collectionId, softwareId) {
    await apiClient.delete(`/collections/${collectionId}/software/${softwareId}`)
  },

  /**
   * Apply collection to configuration
   */
  async applyToConfiguration(configId, collectionId, startingOrder = null) {
    const response = await apiClient.post(`/configurations/${configId}/apply-collection`, {
      collection_id: collectionId,
      starting_order: startingOrder
    })
    return response.data
  }
}
