<template>
  <div class="configuration-list">
    <div class="header">
      <h1>My Configurations</h1>
      <button @click="showCreateModal = true" class="btn-primary">
        + New Configuration
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading">
      <p>Loading configurations...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error">
      <p>Error loading configurations: {{ error }}</p>
      <button @click="fetchConfigurations" class="btn-secondary">Retry</button>
    </div>

    <!-- Empty State -->
    <div v-else-if="configurations.length === 0" class="empty-state">
      <h2>No configurations yet</h2>
      <p>Create your first configuration to get started!</p>
      <button @click="showCreateModal = true" class="btn-primary">Create Configuration</button>
    </div>

    <!-- Configuration Grid -->
    <div v-else class="configurations-grid">
      <div
        v-for="config in configurations"
        :key="config.id"
        class="config-card"
      >
        <div class="config-header">
          <h3>{{ config.name }}</h3>
          <span v-if="config.platform" class="platform-badge">
            {{ config.platform }}
          </span>
        </div>

        <p class="config-description">
          {{ config.description || 'No description' }}
        </p>

        <div class="config-meta">
          <span class="meta-item">
            <strong>Software:</strong> {{ config.software_count || 0 }}
          </span>
          <span class="meta-item">
            <strong>Updated:</strong> {{ formatDate(config.updated_at) }}
          </span>
          <span v-if="config.is_public" class="public-badge">Public</span>
        </div>

        <div class="config-actions">
          <button @click="editConfiguration(config.id)" class="btn-secondary">
            Edit
          </button>
          <button @click="cloneConfiguration(config)" class="btn-secondary">
            Clone
          </button>
          <button @click="confirmDelete(config)" class="btn-danger">
            Delete
          </button>
        </div>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="pagination">
      <button
        @click="changePage(currentPage - 1)"
        :disabled="currentPage === 1"
        class="btn-secondary"
      >
        Previous
      </button>
      <span class="page-info">
        Page {{ currentPage }} of {{ totalPages }}
      </span>
      <button
        @click="changePage(currentPage + 1)"
        :disabled="currentPage === totalPages"
        class="btn-secondary"
      >
        Next
      </button>
    </div>

    <!-- Create Configuration Modal -->
    <div v-if="showCreateModal" class="modal-overlay" @click="showCreateModal = false">
      <div class="modal-content" @click.stop>
        <h2>Create New Configuration</h2>
        <form @submit.prevent="createConfiguration">
          <div class="form-group">
            <label for="name">Name *</label>
            <input
              id="name"
              v-model="newConfig.name"
              type="text"
              required
              placeholder="My Development Setup"
            />
          </div>

          <div class="form-group">
            <label for="description">Description</label>
            <textarea
              id="description"
              v-model="newConfig.description"
              rows="3"
              placeholder="Describe your configuration..."
            ></textarea>
          </div>

          <div class="form-group">
            <label for="platform">Platform</label>
            <select id="platform" v-model="newConfig.platform">
              <option value="">All Platforms</option>
              <option value="windows">Windows</option>
              <option value="linux">Linux</option>
              <option value="macos">macOS</option>
            </select>
          </div>

          <div class="form-group">
            <label>
              <input type="checkbox" v-model="newConfig.is_public" />
              Make this configuration public
            </label>
          </div>

          <div class="modal-actions">
            <button type="button" @click="showCreateModal = false" class="btn-secondary">
              Cancel
            </button>
            <button type="submit" class="btn-primary" :disabled="!newConfig.name">
              Create
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="configToDelete" class="modal-overlay" @click="configToDelete = null">
      <div class="modal-content" @click.stop>
        <h2>Confirm Delete</h2>
        <p>Are you sure you want to delete <strong>{{ configToDelete.name }}</strong>?</p>
        <p class="warning">This action cannot be undone.</p>

        <div class="modal-actions">
          <button @click="configToDelete = null" class="btn-secondary">
            Cancel
          </button>
          <button @click="deleteConfiguration" class="btn-danger">
            Delete
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import configurationService from '@/services/configurationService'

const router = useRouter()

// State
const configurations = ref([])
const isLoading = ref(false)
const error = ref(null)
const currentPage = ref(1)
const totalPages = ref(0)
const total = ref(0)
const perPage = 20

const showCreateModal = ref(false)
const newConfig = ref({
  name: '',
  description: '',
  platform: '',
  is_public: false
})

const configToDelete = ref(null)

// Methods
const fetchConfigurations = async () => {
  try {
    isLoading.value = true
    error.value = null

    const response = await configurationService.listConfigurations({
      page: currentPage.value,
      per_page: perPage
    })

    configurations.value = response.items || []
    total.value = response.total || 0
    totalPages.value = response.total_pages || 0
  } catch (err) {
    console.error('Error fetching configurations:', err)
    error.value = err.message
  } finally {
    isLoading.value = false
  }
}

const createConfiguration = async () => {
  try {
    const created = await configurationService.createConfiguration(newConfig.value)

    // Reset form
    showCreateModal.value = false
    newConfig.value = {
      name: '',
      description: '',
      platform: '',
      is_public: false
    }

    // Navigate to editor
    router.push(`/configurations/${created.id}/edit`)
  } catch (err) {
    console.error('Error creating configuration:', err)
    error.value = err.message
  }
}

const editConfiguration = (configId) => {
  router.push(`/configurations/${configId}/edit`)
}

const cloneConfiguration = async (config) => {
  try {
    const cloned = await configurationService.cloneConfiguration(config.id, {
      new_name: `${config.name} (Copy)`,
      include_software: true
    })

    // Refresh list
    await fetchConfigurations()

    // Navigate to cloned config
    router.push(`/configurations/${cloned.id}/edit`)
  } catch (err) {
    console.error('Error cloning configuration:', err)
    error.value = err.message
  }
}

const confirmDelete = (config) => {
  configToDelete.value = config
}

const deleteConfiguration = async () => {
  try {
    await configurationService.deleteConfiguration(configToDelete.value.id)
    configToDelete.value = null

    // Refresh list
    await fetchConfigurations()
  } catch (err) {
    console.error('Error deleting configuration:', err)
    error.value = err.message
    configToDelete.value = null
  }
}

const changePage = (page) => {
  currentPage.value = page
  fetchConfigurations()
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

// Lifecycle
onMounted(() => {
  fetchConfigurations()
})
</script>

<style scoped>
.configuration-list {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header h1 {
  margin: 0;
  font-size: 2rem;
}

.loading,
.error,
.empty-state {
  text-align: center;
  padding: 3rem;
}

.empty-state h2 {
  margin-bottom: 1rem;
  color: #666;
}

.empty-state p {
  margin-bottom: 2rem;
  color: #999;
}

.configurations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.config-card {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1.5rem;
  background: white;
  transition: box-shadow 0.2s;
}

.config-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.config-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 1rem;
}

.config-header h3 {
  margin: 0;
  font-size: 1.25rem;
  flex: 1;
}

.platform-badge {
  background: #e3f2fd;
  color: #1976d2;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  text-transform: uppercase;
  font-weight: 600;
}

.config-description {
  color: #666;
  margin-bottom: 1rem;
  min-height: 3rem;
}

.config-meta {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 1rem;
  font-size: 0.875rem;
  color: #666;
}

.public-badge {
  background: #4caf50;
  color: white;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  align-self: flex-start;
}

.config-actions {
  display: flex;
  gap: 0.5rem;
}

.config-actions button {
  flex: 1;
  font-size: 0.875rem;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
}

.page-info {
  font-weight: 500;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content h2 {
  margin-top: 0;
  margin-bottom: 1.5rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-group input[type="text"],
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.form-group input[type="checkbox"] {
  margin-right: 0.5rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
}

.warning {
  color: #d32f2f;
  font-weight: 500;
}

/* Button Styles */
.btn-primary {
  background: #1976d2;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
  transition: background 0.2s;
}

.btn-primary:hover:not(:disabled) {
  background: #1565c0;
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  background: white;
  color: #1976d2;
  border: 1px solid #1976d2;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
  transition: all 0.2s;
}

.btn-secondary:hover:not(:disabled) {
  background: #e3f2fd;
}

.btn-secondary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-danger {
  background: #d32f2f;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
  transition: background 0.2s;
}

.btn-danger:hover {
  background: #c62828;
}
</style>
