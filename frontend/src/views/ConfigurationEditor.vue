<template>
  <div class="configuration-editor">
    <!-- Loading State -->
    <div v-if="isLoading" class="loading">
      <p>Loading configuration...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error">
      <p>Error: {{ error }}</p>
      <button @click="$router.push('/configurations')" class="btn-secondary">
        Back to Configurations
      </button>
    </div>

    <!-- Editor -->
    <div v-else class="editor-container">
      <!-- Header -->
      <div class="editor-header">
        <div class="breadcrumb">
          <router-link to="/configurations">Configurations</router-link>
          <span>/</span>
          <span>{{ configuration.name }}</span>
        </div>
        <div class="header-actions">
          <button @click="saveConfiguration" class="btn-primary" :disabled="isSaving">
            {{ isSaving ? 'Saving...' : 'Save Changes' }}
          </button>
          <button @click="$router.push('/configurations')" class="btn-secondary">
            Cancel
          </button>
        </div>
      </div>

      <!-- Configuration Details -->
      <div class="section">
        <h2>Configuration Details</h2>
        <div class="form-grid">
          <div class="form-group">
            <label for="name">Name *</label>
            <input
              id="name"
              v-model="configuration.name"
              type="text"
              required
              placeholder="My Development Setup"
            />
          </div>

          <div class="form-group">
            <label for="platform">Platform</label>
            <select id="platform" v-model="configuration.platform">
              <option value="">All Platforms</option>
              <option value="windows">Windows</option>
              <option value="linux">Linux</option>
              <option value="macos">macOS</option>
            </select>
          </div>

          <div class="form-group full-width">
            <label for="description">Description</label>
            <textarea
              id="description"
              v-model="configuration.description"
              rows="3"
              placeholder="Describe your configuration..."
            ></textarea>
          </div>

          <div class="form-group">
            <label>
              <input type="checkbox" v-model="configuration.is_public" />
              Make this configuration public
            </label>
          </div>
        </div>
      </div>

      <!-- Access Token -->
      <div class="section">
        <h2>Access Token</h2>
        <p class="section-description">
          Use this token with the installation script to apply this configuration.
        </p>
        <div class="token-display">
          <input
            type="text"
            :value="configuration.access_token"
            readonly
            class="token-input"
          />
          <button @click="copyToken" class="btn-secondary">
            {{ tokenCopied ? 'Copied!' : 'Copy' }}
          </button>
          <button @click="regenerateToken" class="btn-secondary">
            Regenerate
          </button>
        </div>
      </div>

      <!-- Software Selection -->
      <div class="section">
        <div class="section-header">
          <h2>Software Packages ({{ selectedSoftware.length }})</h2>
          <div class="header-buttons">
            <button @click="showCollectionModal = true" class="btn-secondary">
              📦 Quick Add from Templates
            </button>
            <button @click="showSoftwareModal = true" class="btn-primary">
              + Add Software
            </button>
          </div>
        </div>

        <p class="section-description">
          Drag and drop to reorder. Software will be installed in this order.
        </p>

        <!-- Empty State -->
        <div v-if="selectedSoftware.length === 0" class="empty-state">
          <p>No software selected yet.</p>
          <button @click="showSoftwareModal = true" class="btn-primary">
            Add Your First Package
          </button>
        </div>

        <!-- Software List with Drag and Drop -->
        <div v-else class="software-list">
          <div
            v-for="(item, index) in selectedSoftware"
            :key="item.id"
            class="software-item"
            :class="{ 'dragging': draggedIndex === index }"
            draggable="true"
            @dragstart="handleDragStart(index, $event)"
            @dragover.prevent="handleDragOver(index, $event)"
            @drop="handleDrop(index, $event)"
            @dragend="handleDragEnd"
          >
            <div class="drag-handle">
              ⋮⋮
            </div>
            <div class="software-info">
              <h4>{{ item.software?.name || 'Unknown' }}</h4>
              <p>{{ item.software?.description || '' }}</p>
              <span class="install-order">Order: {{ item.install_order }}</span>
            </div>
            <button
              @click="removeSoftware(item)"
              class="btn-remove"
              title="Remove"
            >
              ×
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Add Software Modal -->
    <div v-if="showSoftwareModal" class="modal-overlay" @click="showSoftwareModal = false">
      <div class="modal-content large" @click.stop>
        <h2>Add Software</h2>

        <!-- Search -->
        <div class="form-group">
          <input
            v-model="softwareSearchQuery"
            type="text"
            placeholder="Search software..."
            @input="searchSoftware"
          />
        </div>

        <!-- Software Grid -->
        <div v-if="loadingSoftware" class="loading">
          <p>Loading software...</p>
        </div>
        <div v-else-if="availableSoftware.length === 0" class="empty-state">
          <p>No software found.</p>
        </div>
        <div v-else class="software-grid">
          <div
            v-for="software in availableSoftware"
            :key="software.id"
            class="software-card"
            :class="{ 'selected': isSoftwareSelected(software.id) }"
          >
            <h4>{{ software.name }}</h4>
            <p>{{ software.description }}</p>
            <div class="card-actions">
              <button
                v-if="!isSoftwareSelected(software.id)"
                @click="addSoftware(software)"
                class="btn-primary btn-sm"
              >
                Add
              </button>
              <span v-else class="selected-badge">Added</span>
            </div>
          </div>
        </div>

        <!-- Modal Actions -->
        <div class="modal-actions">
          <button @click="showSoftwareModal = false" class="btn-secondary">
            Done
          </button>
        </div>
      </div>
    </div>

    <!-- Collection Browser Modal -->
    <div v-if="showCollectionModal" class="modal-overlay" @click="showCollectionModal = false">
      <div class="modal-content large" @click.stop>
        <h2>Quick Add from Templates</h2>
        <p class="section-description">
          Choose a pre-configured collection to quickly add multiple related software packages.
        </p>

        <!-- Collection Grid -->
        <div v-if="loadingCollections" class="loading">
          <p>Loading templates...</p>
        </div>
        <div v-else-if="collections.length === 0" class="empty-state">
          <p>No templates available.</p>
        </div>
        <div v-else class="collections-grid">
          <div
            v-for="collection in collections"
            :key="collection.id"
            class="collection-card"
          >
            <div class="collection-header">
              <h4>{{ collection.name }}</h4>
              <span v-if="collection.is_featured" class="featured-badge">⭐ Featured</span>
            </div>
            <p>{{ collection.description }}</p>
            <div class="collection-meta">
              <span class="category-badge">{{ collection.category }}</span>
              <span class="count-badge">{{ getCollectionSoftwareCount(collection.id) }} apps</span>
            </div>
            <div class="card-actions">
              <button
                @click="applyCollection(collection)"
                class="btn-primary btn-sm"
              >
                Apply Template
              </button>
            </div>
          </div>
        </div>

        <!-- Modal Actions -->
        <div class="modal-actions">
          <button @click="showCollectionModal = false" class="btn-secondary">
            Close
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import configurationService from '@/services/configurationService'
import softwareService from '@/services/softwareService'
import collectionService from '@/services/collectionService'

const route = useRoute()
const router = useRouter()

// State
const configuration = ref({
  name: '',
  description: '',
  platform: '',
  is_public: false,
  access_token: ''
})

const selectedSoftware = ref([])
const isLoading = ref(false)
const isSaving = ref(false)
const error = ref(null)
const tokenCopied = ref(false)

// Software modal state
const showSoftwareModal = ref(false)
const availableSoftware = ref([])
const loadingSoftware = ref(false)
const softwareSearchQuery = ref('')
let searchTimeout = null

// Collection modal state
const showCollectionModal = ref(false)
const collections = ref([])
const loadingCollections = ref(false)
const collectionDetails = ref({}) // Store details/counts for each collection

// Drag and drop state
const draggedIndex = ref(null)
const dragOverIndex = ref(null)

// Methods
const fetchConfiguration = async () => {
  try {
    isLoading.value = true
    error.value = null

    const configId = route.params.id
    const data = await configurationService.getConfiguration(configId)

    configuration.value = data
    selectedSoftware.value = data.software || []
  } catch (err) {
    console.error('Error fetching configuration:', err)
    error.value = err.message
  } finally {
    isLoading.value = false
  }
}

const saveConfiguration = async () => {
  try {
    isSaving.value = true

    const configId = route.params.id
    await configurationService.updateConfiguration(configId, {
      name: configuration.value.name,
      description: configuration.value.description,
      platform: configuration.value.platform,
      is_public: configuration.value.is_public
    })

    router.push('/configurations')
  } catch (err) {
    console.error('Error saving configuration:', err)
    error.value = err.message
  } finally {
    isSaving.value = false
  }
}

const copyToken = () => {
  navigator.clipboard.writeText(configuration.value.access_token)
  tokenCopied.value = true
  setTimeout(() => {
    tokenCopied.value = false
  }, 2000)
}

const regenerateToken = async () => {
  try {
    const configId = route.params.id
    const data = await configurationService.regenerateToken(configId)
    configuration.value.access_token = data.access_token
  } catch (err) {
    console.error('Error regenerating token:', err)
    error.value = err.message
  }
}

const fetchSoftwareCatalog = async () => {
  try {
    loadingSoftware.value = true

    let response
    if (softwareSearchQuery.value) {
      response = await softwareService.searchSoftware(softwareSearchQuery.value, {
        per_page: 50
      })
    } else {
      response = await softwareService.getCatalog({ per_page: 50 })
    }

    availableSoftware.value = response.items || []
  } catch (err) {
    console.error('Error fetching software:', err)
  } finally {
    loadingSoftware.value = false
  }
}

const searchSoftware = () => {
  if (searchTimeout) {
    clearTimeout(searchTimeout)
  }

  searchTimeout = setTimeout(() => {
    fetchSoftwareCatalog()
  }, 300)
}

const isSoftwareSelected = (softwareId) => {
  return selectedSoftware.value.some(item => item.software_id === softwareId)
}

const addSoftware = async (software) => {
  try {
    const configId = route.params.id
    const maxOrder = selectedSoftware.value.length > 0
      ? Math.max(...selectedSoftware.value.map(s => s.install_order))
      : -1

    const added = await configurationService.addSoftware(configId, {
      software_id: software.id,
      install_order: maxOrder + 1
    })

    // Add software details
    added.software = software
    selectedSoftware.value.push(added)
  } catch (err) {
    console.error('Error adding software:', err)
    error.value = err.message
  }
}

const removeSoftware = async (item) => {
  try {
    const configId = route.params.id
    await configurationService.removeSoftware(configId, item.software_id)

    const index = selectedSoftware.value.findIndex(s => s.id === item.id)
    if (index > -1) {
      selectedSoftware.value.splice(index, 1)
    }
  } catch (err) {
    console.error('Error removing software:', err)
    error.value = err.message
  }
}

// Drag and drop handlers
const handleDragStart = (index, event) => {
  draggedIndex.value = index
  event.dataTransfer.effectAllowed = 'move'
}

const handleDragOver = (index, event) => {
  if (draggedIndex.value === null) return
  dragOverIndex.value = index
}

const handleDrop = async (index, event) => {
  event.preventDefault()

  if (draggedIndex.value === null || draggedIndex.value === index) {
    return
  }

  // Reorder the array
  const items = [...selectedSoftware.value]
  const draggedItem = items[draggedIndex.value]

  items.splice(draggedIndex.value, 1)
  items.splice(index, 0, draggedItem)

  // Update install_order for all items
  const updatedItems = items.map((item, idx) => ({
    software_id: item.software_id,
    install_order: idx
  }))

  try {
    const configId = route.params.id
    const updated = await configurationService.updateSoftwareOrder(configId, updatedItems)
    selectedSoftware.value = updated
  } catch (err) {
    console.error('Error updating order:', err)
    error.value = err.message
  }
}

const handleDragEnd = () => {
  draggedIndex.value = null
  dragOverIndex.value = null
}

// Collection methods
const fetchCollections = async () => {
  try {
    loadingCollections.value = true

    const response = await collectionService.listCollections({
      per_page: 50,
      featured_only: false
    })

    collections.value = response.items || []

    // Fetch details for each collection to get software count
    for (const collection of collections.value) {
      try {
        const details = await collectionService.getCollection(collection.id)
        collectionDetails.value[collection.id] = details
      } catch (err) {
        console.error(`Error fetching collection ${collection.id}:`, err)
      }
    }
  } catch (err) {
    console.error('Error fetching collections:', err)
  } finally {
    loadingCollections.value = false
  }
}

const getCollectionSoftwareCount = (collectionId) => {
  const details = collectionDetails.value[collectionId]
  return details?.software_count || 0
}

const applyCollection = async (collection) => {
  try {
    const configId = route.params.id
    const updated = await collectionService.applyToConfiguration(configId, collection.id)

    // Update selected software list
    selectedSoftware.value = updated

    // Close modal
    showCollectionModal.value = false

    // Show success message (you could add a toast notification here)
    console.log(`Applied collection: ${collection.name}`)
  } catch (err) {
    console.error('Error applying collection:', err)
    error.value = err.message
  }
}

// Lifecycle
onMounted(() => {
  fetchConfiguration()
  fetchSoftwareCatalog()
  fetchCollections()
})
</script>

<style scoped>
.configuration-editor {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.loading,
.error {
  text-align: center;
  padding: 3rem;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #e0e0e0;
}

.breadcrumb {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  font-size: 0.875rem;
}

.breadcrumb a {
  color: #1976d2;
  text-decoration: none;
}

.breadcrumb a:hover {
  text-decoration: underline;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

.section {
  background: white;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 2rem;
  margin-bottom: 2rem;
}

.section h2 {
  margin-top: 0;
  margin-bottom: 0.5rem;
}

.section-description {
  color: #666;
  margin-bottom: 1.5rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.section-header h2 {
  margin: 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group.full-width {
  grid-column: 1 / -1;
}

.form-group label {
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-group input[type="text"],
.form-group textarea,
.form-group select {
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.form-group input[type="checkbox"] {
  margin-right: 0.5rem;
}

.token-display {
  display: flex;
  gap: 1rem;
}

.token-input {
  flex: 1;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-family: monospace;
  background: #f5f5f5;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  color: #666;
}

.empty-state p {
  margin-bottom: 1rem;
}

.software-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.software-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: white;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  cursor: move;
  transition: all 0.2s;
}

.software-item:hover {
  background: #f5f5f5;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.software-item.dragging {
  opacity: 0.5;
}

.drag-handle {
  font-size: 1.5rem;
  color: #999;
  cursor: grab;
  user-select: none;
}

.software-info {
  flex: 1;
}

.software-info h4 {
  margin: 0 0 0.25rem 0;
}

.software-info p {
  margin: 0;
  font-size: 0.875rem;
  color: #666;
}

.install-order {
  display: inline-block;
  margin-top: 0.5rem;
  padding: 0.25rem 0.5rem;
  background: #e3f2fd;
  color: #1976d2;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.btn-remove {
  background: none;
  border: none;
  color: #d32f2f;
  font-size: 2rem;
  cursor: pointer;
  padding: 0;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  transition: background 0.2s;
}

.btn-remove:hover {
  background: #ffebee;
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
  max-width: 600px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content.large {
  max-width: 900px;
}

.modal-content h2 {
  margin-top: 0;
  margin-bottom: 1.5rem;
}

.software-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
  max-height: 60vh;
  overflow-y: auto;
  padding: 1rem 0;
}

.software-card {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 1rem;
  transition: all 0.2s;
}

.software-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.software-card.selected {
  border-color: #4caf50;
  background: #f1f8e9;
}

.software-card h4 {
  margin: 0 0 0.5rem 0;
}

.software-card p {
  margin: 0 0 1rem 0;
  font-size: 0.875rem;
  color: #666;
  min-height: 3rem;
}

.card-actions {
  display: flex;
  justify-content: flex-end;
}

.selected-badge {
  color: #4caf50;
  font-weight: 600;
  font-size: 0.875rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  padding-top: 1rem;
  border-top: 1px solid #e0e0e0;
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

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
}

/* Collection Styles */
.header-buttons {
  display: flex;
  gap: 0.5rem;
}

.collections-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
  max-height: 60vh;
  overflow-y: auto;
  padding: 1rem 0;
}

.collection-card {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 1.5rem;
  transition: all 0.2s;
  background: white;
}

.collection-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.collection-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 0.75rem;
}

.collection-header h4 {
  margin: 0;
  font-size: 1.1rem;
}

.featured-badge {
  background: #ffd700;
  color: #000;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.collection-card p {
  margin: 0 0 1rem 0;
  font-size: 0.875rem;
  color: #666;
  min-height: 3rem;
}

.collection-meta {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.category-badge {
  background: #e3f2fd;
  color: #1976d2;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: capitalize;
}

.count-badge {
  background: #f5f5f5;
  color: #666;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}
</style>
