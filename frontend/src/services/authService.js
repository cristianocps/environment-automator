import api from './api'

const authService = {
  /**
   * Get current authenticated user
   */
  async getCurrentUser() {
    const response = await api.get('/auth/me')
    return response.data
  },

  /**
   * Logout user
   */
  async logout() {
    const response = await api.post('/auth/logout')
    return response.data
  },

  /**
   * Get GitHub OAuth login URL
   */
  getGithubLoginUrl() {
    return `${import.meta.env.VITE_API_BASE_URL}/api/v1/auth/github/login`
  },

  /**
   * Get Google OAuth login URL
   */
  getGoogleLoginUrl() {
    return `${import.meta.env.VITE_API_BASE_URL}/api/v1/auth/google/login`
  }
}

export default authService
