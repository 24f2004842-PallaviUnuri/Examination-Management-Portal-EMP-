<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'

const router = useRouter()
const slots = ref([])
const selectedSlotId = ref(null)
const students = ref([])
const loading = ref(false)
const error = ref('')
const slotInfo = ref(null)
const examinations = computed(() => {
  const grouped = new Map()
  for (const slot of slots.value) {
    if (!grouped.has(slot.examination_id)) {
      grouped.set(slot.examination_id, { id: slot.examination_id, name: slot.examination_name, slots: [] })
    }
    grouped.get(slot.examination_id).slots.push(slot)
  }
  return Array.from(grouped.values())
})

async function loadSlots() {
  try {
    const response = await api.get('/examiner/slots')
    slots.value = (response.data.slots || []).filter(slot => slot.status != "cancelled")
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load slots.'
  }
}

async function loadStudents(slotId) {
  if (!slotId) return

  try {
    loading.value = true
    error.value = ''
    selectedSlotId.value = slotId
    const response = await api.get(`/examiner/slots/${slotId}/students`)
    students.value = response.data.students || []
    slotInfo.value = {
      examination_name: response.data.examination_name,
      total_booked: response.data.total_booked,
    }
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load students.'
  } finally {
    loading.value = false
  }
}

function goEvaluate(bookingId) {
  router.push(`/examiner/evaluate/${bookingId}`)
}

function formatDate(val) {
  return val ? new Date(val).toLocaleString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit' }) : '-'
}

function formatSlotDate(val) {
  if (!val) return '-'
  return new Date(`${val}T00:00:00`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(() => {
  loadSlots()
})
</script>

<template>
  <div class="container-fluid py-4">

    <div class="mb-4">
      <h4 class="fw-bold">Booked Students</h4>
      <p class="text-muted">Choose an examination and slot to view booked students and evaluate them.</p>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    
    <div v-if="slots.length === 0" class="alert alert-info">No examination slots are available yet.</div>
    <div v-else class="row g-3 mb-4">
      <div v-for="examination in examinations" :key="examination.id" class="col-12 col-xl-6">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white d-flex justify-content-between align-items-start gap-3 py-3">
            <div>
              <h5 class="fw-semibold mb-1">{{ examination.name }}</h5>
              <span class="text-muted small">{{ examination.slots.length }} slot{{ examination.slots.length === 1 ? '' : 's' }}</span>
            </div>
            <span class="badge bg-primary rounded-pill">
              {{ examination.slots.reduce((sum, slot) => sum + slot.booked_count, 0) }} students
            </span>
          </div>
          <div class="list-group list-group-flush">
            <button
              v-for="slot in examination.slots"
              :key="slot.id"
              type="button"
              class="list-group-item list-group-item-action d-flex justify-content-between align-items-center gap-3"
              :class="{ active: selectedSlotId === slot.id }"
              @click="loadStudents(slot.id)"
            >
              <span>
                <span class="d-block fw-semibold">{{ formatSlotDate(slot.date) }}</span>
                <span class="small" :class="selectedSlotId === slot.id ? 'text-white-50' : 'text-muted'">
                  {{ slot.start_time }} – {{ slot.end_time }}
                </span>
              </span>
              <span class="badge" :class="selectedSlotId === slot.id ? 'bg-light text-primary' : 'bg-primary-subtle text-primary'">
                {{ slot.booked_count }} / {{ slot.max_capacity }} booked
              </span>
            </button>
          </div>
        </div>
      </div>
    </div>

    
    <div v-if="selectedSlotId">
      <div class="card shadow-sm">
        <div class="card-header bg-white py-3 d-flex justify-content-between align-items-center">
          <h5 class="mb-0">
            Students
            <span v-if="slotInfo" class="text-muted small ms-2">
              — {{ slotInfo.examination_name }} ({{ slotInfo.total_booked }} booked)
            </span>
          </h5>
        </div>
        <div class="card-body p-0">

          <div v-if="loading" class="text-center py-4">
            <div class="spinner-border text-primary"></div>
          </div>

          <div v-else class="table-responsive">
            <table class="table table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th>Booking ID</th>
                  <th>Student</th>
                  <th>Email</th>
                  <th>Booked On</th>
                  <th>Status</th>
                  <th class="text-center">Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="student in students" :key="student.booking_id">
                  <td>{{ student.booking_id }}</td>
                  <td>{{ student.username }}</td>
                  <td>{{ student.email }}</td>
                  <td class="small text-muted">{{ formatDate(student.booking_date) }}</td>
                  <td>
                    <span :class="student.booking_status === 'completed' ? 'badge bg-success' : 'badge bg-primary'">
                      {{ student.booking_status === 'completed' ? 'Evaluated' : 'Booked' }}
                    </span>
                  </td>
                  <td class="text-center">
                    <button
                      :class="student.booking_status === 'completed' ? 'btn btn-sm btn-outline-warning' : 'btn btn-sm btn-outline-success'"
                      @click="goEvaluate(student.booking_id)"
                    >
                      {{ student.booking_status === 'completed' ? 'Re-evaluate' : 'Evaluate' }}
                    </button>
                  </td>
                </tr>
                <tr v-if="students.length === 0">
                  <td colspan="6" class="text-center text-muted py-4">
              No students are booked for this slot yet.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

        </div>
      </div>
    </div>

  </div>
</template>
