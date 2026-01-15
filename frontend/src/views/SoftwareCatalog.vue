<template>
  <div class="software-catalog">
    <div class="header">
      <h1>Software Catalog</h1>
      <p>Browse and select software for your configuration</p>
    </div>

    <!-- Search and Filters -->
    <div class="filters">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search software..."
        class="search-input"
        @input="handleSearch"
      />
      <select v-model="selectedCategory" class="category-select" @change="fetchSoftware">
        <option value="">All Categories</option>
        <option v-for="category in categories" :key="category" :value="category">
          {{ category }}
        </option>
      </select>
      <select v-model="selectedPlatform" class="platform-select" @change="fetchSoftware">
        <option value="">All Platforms</option>
        <option value="windows">Windows</option>
        <option value="linux">Linux</option>
        <option value="macos">macOS</option>
      </select>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading">
      <div class="spinner"></div>
      <p>Loading software...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error">
      <p>Error loading software: {{ error }}</p>
      <button @click="fetchSoftware" class="btn-retry">Retry</button>
    </div>

    <!-- Software Grid -->
    <div v-else class="software-grid">
      <div
        v-for="software in softwareList"
        :key="software.id"
        class="software-card"
        @click="viewDetails(software)"
      >
        <div class="software-icon">
          <img v-if="software.logo_url" :src="software.logo_url" :alt="software.name" />
          <div v-else class="placeholder-icon">{{ software.name.charAt(0) }}</div>
        </div>
        <div class="software-info">
          <h3>{{ software.name }}</h3>
          <p class="description">{{ truncate(software.description, 100) }}</p>
          <span class="category-badge">{{ software.category }}</span>
        </div>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="pagination">
      <button
        @click="changePage(currentPage - 1)"
        :disabled="currentPage === 1"
        class="btn-page"
      >
        Previous
      </button>
      <span class="page-info">Page {{ currentPage }} of {{ totalPages }}</span>
      <button
        @click="changePage(currentPage + 1)"
        :disabled="currentPage === totalPages"
        class="btn-page"
      >
        Next
      </button>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import softwareService from '@/services/softwareService'

export default {
  name: 'SoftwareCatalog',
  setup() {
    const store = useStore()
    const router = useRouter()

    const searchQuery = ref('')
    const selectedCategory = ref('')
    const selectedPlatform = ref('')
    const currentPage = ref(1)
    const perPage = ref(20)
    const totalPages = ref(0)
    const total = ref(0)
    const softwareList = ref([])
    const categories = ref([])
    const isLoading = ref(false)
    const error = ref(null)
    const searchTimeout = ref(null)

    const fetchSoftware = async () => {
      try {
        isLoading.value = true
        error.value = null

        let response
        if (searchQuery.value) {
          response = await softwareService.searchSoftware(searchQuery.value, {
            category: selectedCategory.value,
            platform: selectedPlatform.value,
            page: currentPage.value,
            per_page: perPage.value
          })
        } else {
          response = await softwareService.getCatalog({
            category: selectedCategory.value,
            platform: selectedPlatform.value,
            page: currentPage.value,
            per_page: perPage.value
          })
        }

        softwareList.value = response.items || []
        total.value = response.total || 0
        totalPages.value = response.total_pages || 0
      } catch (err) {
        console.error('Error fetching software:', err)
        error.value = err.message
      } finally {
        isLoading.value = false
      }
    }

    const fetchCategories = async () => {
      try {
        const cats = await softwareService.getCategories()
        categories.value = cats
      } catch (err) {
        console.error('Error fetching categories:', err)
      }
    }

    const handleSearch = () => {
      // Debounce search
      if (searchTimeout.value) {
        clearTimeout(searchTimeout.value)
      }
      searchTimeout.value = setTimeout(() => {
        currentPage.value = 1
        fetchSoftware()
      }, 300)
    }

    const changePage = (page) => {
      currentPage.value = page
      fetchSoftware()
    }

    const viewDetails = (software) => {
      // Navigate to software details or add to configuration
      console.log('View details:', software)
    }

    const truncate = (text, length) => {
      if (!text) return ''
      return text.length > length ? text.substring(0, length) + '...' : text
    }

    onMounted(() => {
      fetchSoftware()
      fetchCategories()
    })

    return {
      searchQuery,
      selectedCategory,
      selectedPlatform,
      currentPage,
      totalPages,
      softwareList,
      categories,
      isLoading,
      error,
      handleSearch,
      fetchSoftware,
      changePage,
      viewDetails,
      truncate
    }
  }
}
</script>

<style scoped>
.software-catalog {
  padding: 2rem 0;
}

.header {
  margin-bottom: 2rem;
}

.header h1 {
  margin-bottom: 0.5rem;
}

.header p {
  color: #666;
}

.filters {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.search-input,
.category-select,
.platform-select {
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.search-input {
  flex: 1;
}

.category-select,
.platform-select {
  min-width: 150px;
}

.loading,
.error {
  text-align: center;
  padding: 3rem;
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
  color: #e74c3c;
}

.btn-retry {
  background: #3498db;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 1rem;
}

.software-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.software-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.software-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.software-icon {
  width: 64px;
  height: 64px;
  margin-bottom: 1rem;
}

.software-icon img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.placeholder-icon {
  width: 100%;
  height: 100%;
  background: #3498db;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  font-weight: bold;
  border-radius: 8px;
}

.software-info h3 {
  margin-bottom: 0.5rem;
  font-size: 1.25rem;
}

.description {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.75rem;
  line-height: 1.4;
}

.category-badge {
  display: inline-block;
  background: #ecf0f1;
  color: #34495e;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.85rem;
  text-transform: capitalize;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-page {
  background: #3498db;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-page:hover:not(:disabled) {
  background: #2980b9;
}

.btn-page:disabled {
  background: #95a5a6;
  cursor: not-allowed;
}

.page-info {
  color: #666;
}
</style>

