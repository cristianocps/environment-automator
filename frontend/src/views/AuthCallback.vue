<template>
  <div class="auth-callback">
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>Authenticating...</p>
    </div>
    <div v-else-if="error" class="error">
      <h2>Authentication Failed</h2>
      <p>{{ error }}</p>
      <router-link to="/login" class="btn-primary">Try Again</router-link>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'

export default {
  name: 'AuthCallback',
  setup() {
    const router = useRouter()
    const store = useStore()
    const loading = ref(true)
    const error = ref(null)

    onMounted(async () => {
      try {
        // Get tokens from URL parameters
        const urlParams = new URLSearchParams(window.location.search)
        const accessToken = urlParams.get('access_token')
        const refreshToken = urlParams.get('refresh_token')
        const errorParam = urlParams.get('error')

        if (errorParam) {
          error.value = errorParam
          loading.value = false
          return
        }

        if (!accessToken || !refreshToken) {
          error.value = 'No tokens received from authentication provider'
          loading.value = false
          return
        }

        // Store tokens
        store.dispatch('auth/setTokens', { accessToken, refreshToken })

        // Fetch user data
        await store.dispatch('auth/fetchUser')

        // Redirect to dashboard
        router.push('/dashboard')
      } catch (err) {
        console.error('Auth callback error:', err)
        error.value = err.message || 'Authentication failed'
        loading.value = false
      }
    })

    return {
      loading,
      error
    }
  }
}
</script>

<style scoped>
.auth-callback {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
}

.loading, .error {
  text-align: center;
  padding: 2rem;
}

.spinner {
  border: 4px solid #f3f3f3;
  border-top: 4px solid #3498db;
  border-radius: 50%;
  width: 50px;
  height: 50px;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error {
  background: white;
  padding: 3rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.error h2 {
  color: #e74c3c;
  margin-bottom: 1rem;
}

.btn-primary {
  display: inline-block;
  background: #3498db;
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  text-decoration: none;
  margin-top: 1rem;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #2980b9;
}
</style>
