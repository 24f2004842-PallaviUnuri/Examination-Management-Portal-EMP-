<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const bookings = ref([])
const slots = ref([])
const errorMessage = ref('')
const message = ref('')
const searchQuery = ref('')
const statusFilter = ref('')
const loading = ref(false)

const rescheduleModal = ref(false)
const selectedBooking = ref(null)
const newSlotId = ref('')
const rescheduling = ref(false)

async function fetchBookings() {
  try {
    loading.value = true
    errorMessage.value = ''
    const params = {}
    if (searchQuery.value) params.search = searchQuery.value
    if (statusFilter.value) params.status = statusFilter.value
    const response = await api.get('/admin/bookings', { params })
    bookings.value = response.data.bookings || []
  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to fetch bookings.'
  } finally {
    loading.value = false
  }
}

async function fetchSlotsForReschedule(examId) {
  try {
    const response = await api.get('/admin/slots', { params: { exam_id: examId } })
    slots.value = response.data.slots || []
  } catch (err) {
    slots.value = []
  }
}

function openReschedule(booking) {
  selectedBooking.value = booking
  newSlotId.value = ''
  message.value = ''
  errorMessage.value = ''
  rescheduleModal.value = true
  fetchSlotsForReschedule(booking.examination_id)
}

function closeReschedule() {
  rescheduleModal.value = false
  selectedBooking.value = null
}

async function submitReschedule() {
  if (!newSlotId.value) {
    errorMessage.value = 'Please select a new slot.'
    return
  }

  try {
    rescheduling.value = true
    errorMessage.value = ''

    await api.put(`/admin/bookings/${selectedBooking.value.id}/reschedule`, {
      new_slot_id: parseInt(newSlotId.value),
    })

    message.value = 'Booking rescheduled successfully.'
    closeReschedule()
    await fetchBookings()
  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to reschedule booking.'
  } finally {
    rescheduling.value = false
  }
}

function statusBadge(status) {
  if (status === 'booked') return 'bg-primary'
  if (status === 'cancelled') return 'bg-danger'
  if (status === 'completed') return 'bg-primary'
  return 'bg-secondary'
}

function formatDate(date) {
  if (!date) return '-'
  const value = /^\d{4}-\d{2}-\d{2}$/.test(date) ? new Date(`${date}T00:00:00`) : new Date(date)
  return value.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(() => fetchBookings())
</script>

<template>
  <div class="container-fluid py-4">

    <div class="mb-4">
      <h3 class="fw-bold">All Bookings</h3>
      <p class="text-muted">View and manage all examination bookings.</p>
    </div>

    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div v-if="errorMessage && !rescheduleModal" class="alert alert-danger">{{ errorMessage }}</div>

    
    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-2 align-items-end">
          <div class="col-md-4">
            <label class="form-label">Search Student</label>
            <input
              type="text"
              class="form-control"
              v-model="searchQuery"
              placeholder="Search by student username..."
              @keyup.enter="fetchBookings"
            />
          </div>
          <div class="col-md-3">
            <label class="form-label">Status</label>
            <select class="form-select" v-model="statusFilter">
              <option value="">All</option>
              <option value="booked">Booked</option>
              <option value="cancelled">Cancelled</option>
              <option value="completed">Completed</option>
            </select>
          </div>
          <div class="col-auto">
            <button class="btn btn-primary" @click="fetchBookings">Filter</button>
          </div>
          <div class="col-auto">
            <button class="btn btn-outline-secondary" @click="searchQuery = ''; statusFilter = ''; fetchBookings()">Clear</button>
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
                <th>Student</th>
                <th>Examination</th>
                <th>Examiner</th>
                <th>Slot Date</th>
                <th>Time</th>
                <th>Status</th>
                <th class="text-center">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="booking in bookings" :key="booking.id">
                <td>{{ booking.id }}</td>
                <td>
                  <div>{{ booking.student_username }}</div>
                  <div class="text-muted small">{{ booking.student_email }}</div>
                </td>
                <td>
                  <div>{{ booking.examination_name }}</div>
                  <div class="text-muted small">{{ booking.course_name }}</div>
                </td>
                <td>{{ booking.examiner_name }}</td>
                <td>{{ formatDate(booking.slot_date) }}</td>
                <td class="small">{{ booking.slot_start_time }} - {{ booking.slot_end_time }}</td>
                <td>
                  <span class="badge" :class="statusBadge(booking.status)">
                    {{ booking.status }}
                  </span>
                </td>
                <td class="text-center">
                  <button
                    v-if="booking.status === 'booked'"
                    class="btn btn-sm btn-outline-warning"
                    @click="openReschedule(booking)"
                  >
                    Reschedule
                  </button>
                  <span v-else class="text-muted small">-</span>
                </td>
              </tr>
              <tr v-if="bookings.length === 0">
                <td colspan="8" class="text-center text-muted py-4">No bookings found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    
    <div v-if="rescheduleModal" class="modal d-block" style="background: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Reschedule Booking</h5>
            <button class="btn-close" @click="closeReschedule"></button>
          </div>
          <div class="modal-body">

            <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>

            <p class="mb-3">
              Rescheduling booking for <strong>{{ selectedBooking?.student_username }}</strong>
              — <em>{{ selectedBooking?.examination_name }}</em>
            </p>

            <div class="mb-3">
              <label class="form-label fw-semibold">Select New Slot</label>
              <select class="form-select" v-model="newSlotId">
                <option value="" disabled>-- Select a slot --</option>
                <option
                  v-for="slot in slots"
                  :key="slot.id"
                  :value="slot.id"
                  :disabled="slot.id === selectedBooking?.slot_id || slot.booked_count >= slot.max_capacity"
                >
                  {{ formatDate(slot.date) }} {{ slot.start_time }}–{{ slot.end_time }}
                  | {{ slot.examiner_name }}
                  | {{ slot.booked_count }}/{{ slot.max_capacity }} booked
                  <span v-if="slot.booked_count >= slot.max_capacity"> (FULL)</span>
                </option>
              </select>
            </div>

          </div>
          <div class="modal-footer">
            <button class="btn btn-outline-secondary" @click="closeReschedule">Cancel</button>
            <button class="btn btn-warning" :disabled="rescheduling" @click="submitReschedule">
              <span v-if="rescheduling">
                <span class="spinner-border spinner-border-sm me-1"></span> Saving...
              </span>
              <span v-else>Reschedule</span>
            </button>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>
