<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const slots = ref([])
const errorMessage = ref('')
const searchQuery = ref('')
const loading = ref(false)

function formatDate(date) {
  if (!date) return '-'
  const value = /^\d{4}-\d{2}-\d{2}$/.test(date) ? new Date(`${date}T00:00:00`) : new Date(date)
  return value.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

async function fetchSlots() {
  try {
    loading.value = true
    const params = {}
    if (searchQuery.value) params.search = searchQuery.value
    const response = await api.get('/admin/slots', { params })
    slots.value = response.data.slots || []
  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to fetch slots.'
  } finally {
    loading.value = false
  }
}

onMounted(() => fetchSlots())
</script>

<template>
  <div class="container-fluid py-4">

    <div class="mb-4">
      <h3 class="fw-bold">All Examination Slots</h3>
      <p class="text-muted">View all slots created across all examinations.</p>
    </div>

    <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>

    
    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-2 align-items-end">
          <div class="col-md-5">
            <label class="form-label">Search by Examination</label>
            <input
              type="text"
              class="form-control"
              v-model="searchQuery"
              placeholder="Search examination name..."
              @keyup.enter="fetchSlots"
            />
          </div>
          <div class="col-auto">
            <button class="btn btn-primary" @click="fetchSlots">Search</button>
          </div>
          <div class="col-auto">
            <button class="btn btn-outline-secondary" @click="searchQuery = ''; fetchSlots()">Clear</button>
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
                <th>Examiner</th>
                <th>Date</th>
                <th>Time</th>
                <th>Capacity</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="slot in slots" :key="slot.id">
                <td>{{ slot.id }}</td>
                <td>{{ slot.examination_name }}</td>
                <td class="text-muted small">{{ slot.course_name }}</td>
                <td>{{ slot.examiner_name }}</td>
                <td>{{ formatDate(slot.date) }}</td>
                <td class="small">{{ slot.start_time }} - {{ slot.end_time }}</td>
                <td>{{ slot.booked_count }}/{{ slot.max_capacity }}</td>
                <td>
                  <span
                    class="badge"
                    :class="{
                      'bg-success': slot.status === 'available',
                      'bg-danger': slot.status === 'full',
                      'bg-primary': slot.status === 'completed',
                      'bg-warning': slot.status === 'cancelled',
                    }"
                  >
                    {{ slot.status }}
                  </span>
                </td>
              </tr>
              <tr v-if="slots.length === 0">
                <td colspan="8" class="text-center text-muted py-4">No slots found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

  </div>
</template>
