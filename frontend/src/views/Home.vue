<template>
  <div class="home">
    <h1>Welcome to Cloud PC Setup</h1>
    <p>Automate your PC setup with ease</p>
    <router-link to="/login" class="btn-primary">Get Started</router-link>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.home {
  text-align: center;
  padding: 4rem 2rem;
}

h1 {
  font-size: 3rem;
  margin-bottom: 1rem;
}

p {
  font-size: 1.5rem;
  color: #666;
  margin-bottom: 2rem;
}

.btn-primary {
  display: inline-block;
  background: #3498db;
  color: white;
  padding: 1rem 2rem;
  border-radius: 4px;
  text-decoration: none;
  font-size: 1.2rem;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #2980b9;
}
</style>
