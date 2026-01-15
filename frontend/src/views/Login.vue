<template>
  <div class="login">
    <div class="login-card">
      <h1>Login to Cloud PC Setup</h1>
      <p>Sign in with your account to continue</p>

      <div class="oauth-buttons">
        <a :href="githubLoginUrl" class="btn-oauth btn-github">
          <span>Sign in with GitHub</span>
        </a>
        <a :href="googleLoginUrl" class="btn-oauth btn-google">
          <span>Sign in with Google</span>
        </a>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import authService from '@/services/authService'

export default {
  name: 'Login',
  setup() {
    const githubLoginUrl = computed(() => authService.getGithubLoginUrl())
    const googleLoginUrl = computed(() => authService.getGoogleLoginUrl())

    return {
      githubLoginUrl,
      googleLoginUrl
    }
  }
}
</script>

<style scoped>
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
}

.login-card {
  background: white;
  padding: 3rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  text-align: center;
  max-width: 400px;
  width: 100%;
}

h1 {
  font-size: 2rem;
  margin-bottom: 1rem;
}

p {
  color: #666;
  margin-bottom: 2rem;
}

.oauth-buttons {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.btn-oauth {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  border-radius: 4px;
  text-decoration: none;
  color: white;
  font-weight: 500;
  transition: opacity 0.2s;
}

.btn-oauth:hover {
  opacity: 0.9;
}

.btn-github {
  background: #333;
}

.btn-google {
  background: #4285f4;
}
</style>
