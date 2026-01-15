import api from './api'

const installationService = {
  /**
   * Get user's installation sessions
   */
  async getInstallations() {
    const response = await api.get('/installations')
    return response.data
  },

  /**
   * Get installation session by ID
   */
  async getSession(sessionId) {
    const response = await api.get(`/installations/${sessionId}`)
    return response.data
  },

  /**
   * Get installation logs
   */
  async getLogs(sessionId) {
    const response = await api.get(`/installations/${sessionId}/logs`)
    return response.data
  },

  /**
   * Delete installation history
   */
  async deleteSession(sessionId) {
    const response = await api.delete(`/installations/${sessionId}`)
    return response.data
  },

  /**
   * Export installation logs
   */
  async exportLogs(sessionId) {
    const response = await api.get(`/installations/${sessionId}/logs/export`, {
      responseType: 'blob'
    })
    return response
  }
}

export default installationService
