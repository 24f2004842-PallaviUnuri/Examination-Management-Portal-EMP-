<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const examinations = ref([])
const errorMessage = ref('')
const searchQuery = ref('')
const loading = ref(false)
const publishingExamId = ref(null)
const actionMessage = ref('')

async function fetchHistory() {
  try {
    loading.value = true
    const params = {}
    if (searchQuery.value) params.search = searchQuery.value
    const response = await api.get('/admin/history', { params })
    examinations.value = response.data.examinations || []
  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to fetch history.'
  } finally {
    loading.value = false
  }
}

async function publishResults(exam) {
  try {
    publishingExamId.value = exam.id
    actionMessage.value = ''
    const response = await api.post(`/admin/examinations/${exam.id}/publish-results`)
    actionMessage.value = response.data.message
    await fetchHistory()
  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to publish results.'
  } finally {
    publishingExamId.value = null
  }
}

function statusBadge(status) {
  const map = {
    draft: 'bg-warning text-dark',
    slot_creation: 'bg-info text-dark',
    booking_open: 'bg-primary',
    closed: 'bg-secondary',
    completed: 'bg-success',
  }
  return map[status] || 'bg-secondary'
}

onMounted(() => fetchHistory())
</script>

<template>
  <div class="container-fluid py-4">

    <div class="mb-4">
      <h3 class="fw-bold">Examination History</h3>
      <p class="text-muted">Complete history of all examinations and bookings.</p>
    </div>

    <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>
    <div v-if="actionMessage" class="alert alert-success">{{ actionMessage }}</div>

    
    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-2 align-items-end">
          <div class="col-md-5">
            <label class="form-label">Search</label>
            <input
              type="text"
              class="form-control"
              v-model="searchQuery"
              placeholder="Search examination name..."
              @keyup.enter="fetchHistory"
            />
          </div>
          <div class="col-auto">
            <button class="btn btn-primary" @click="fetchHistory">Search</button>
          </div>
          <div class="col-auto">
            <button class="btn btn-outline-secondary" @click="searchQuery = ''; fetchHistory()">Clear</button>
          </div>
        </div>
      </div>
    </div>

    
    <div class="card shadow-sm">
      <div class="card-body p-0">
        <div v-if="loading" class="text-center py-4">
          <div class="spinner-border text-primary"></div>
        </div>
        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>ID</th>
                <th>Examination</th>
                <th>Course</th>
                <th>Type</th>
                <th>Slots</th>
                <th>Bookings</th>
                <th>Completed</th>
                <th>Results</th>
                <th>Status</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="exam in examinations" :key="exam.id">
                <td>{{ exam.id }}</td>
                <td>{{ exam.name }}</td>
                <td class="text-muted small">{{ exam.course_name }}</td>
                <td>{{ exam.exam_type }}</td>
                <td>{{ exam.total_slots }}</td>
                <td>{{ exam.total_bookings }}</td>
                <td>{{ exam.completed_bookings }}</td>
                <td>
                  <span class="small d-block mb-1">{{ exam.published_results }} published</span>
                  <button
                    v-if="exam.completed_bookings > exam.published_results"
                    class="btn btn-sm btn-outline-success"
                    :disabled="publishingExamId === exam.id"
                    @click="publishResults(exam)"
                  >{{ publishingExamId === exam.id ? 'Publishing…' : 'Publish results' }}</button>
                  <span v-else-if="exam.published_results > 0" class="badge bg-success">Results published</span>
                  <span v-else class="text-muted small">No evaluations</span>
                </td>
                <td>
                  <span class="badge" :class="statusBadge(exam.status)">
                    {{ exam.status }}
                  </span>
                </td>
                <td class="small text-muted">
                  {{ new Date(exam.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }) }}
                </td>
              </tr>
              <tr v-if="examinations.length === 0">
                <td colspan="10" class="text-center text-muted py-4">No examination history found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

  </div>
</template>
