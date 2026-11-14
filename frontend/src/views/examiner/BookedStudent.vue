<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'

const router = useRouter()
const slots = ref([])
const selectedSlotId = ref(null)
const students = ref([])
const loading = ref(false)
const error = ref('')
const slotInfo = ref(null)

async function loadSlots() {
  try {
    const response = await api.get('/examiner/slots')
    slots.value = response.data.slots || []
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
  return val ? new Date(val).toLocaleString() : '-'
}

onMounted(() => {
  loadSlots()
})
</script>

<template>
  <div class="container-fluid py-4">

    <div class="mb-4">
      <h4 class="fw-bold">Booked Students</h4>
      <p class="text-muted">Select a slot to view booked students and evaluate them.</p>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    
    <div class="card shadow-sm mb-4">
      <div class="card-header bg-white py-3">
        <h5 class="mb-0">Select Slot</h5>
      </div>
      <div class="card-body">
        <div class="row g-2 align-items-end">
          <div class="col-md-6">
            <label class="form-label">Slot</label>
            <select class="form-select" v-model="selectedSlotId" @change="loadStudents(selectedSlotId)">
              <option value="" disabled selected>-- Select a slot --</option>
              <option v-for="slot in slots" :key="slot.id" :value="slot.id">
                {{ slot.examination_name }} | {{ slot.date }} {{ slot.start_time }} - {{ slot.end_time }}
                ({{ slot.booked_count }}/{{ slot.max_capacity }} booked)
              </option>
            </select>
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
                    No students booked for this slot.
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
