<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const bookings = ref([])
const error = ref(null)
const message = ref('')
const cancelling = ref(null)

function formatDate(date) {
  if (!date) return '—'
  const value = /^\d{4}-\d{2}-\d{2}$/.test(date) ? new Date(`${date}T00:00:00`) : new Date(date)
  return value.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

async function loadBookings() {
  try {
    const response = await api.get('/student/bookings')
    bookings.value = response.data.bookings || []
  } catch (err) {
    console.error(err)
    error.value = err.response?.data?.error || 'Unable to load bookings.'
  }
}

async function cancelBooking(bookingId) {
  if (!confirm('Are you sure you want to cancel this booking?')) return

  try {
    cancelling.value = bookingId
    error.value = null
    message.value = ''
    await api.delete(`/student/bookings/${bookingId}`)
    message.value = 'Booking cancelled successfully.'
    await loadBookings()
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to cancel booking.'
  } finally {
    cancelling.value = null
  }
}

function statusBadge(status) {
  if (status === 'booked') return 'badge bg-primary'
  if (status === 'completed') return 'badge bg-success'
  if (status === 'cancelled') return 'badge bg-danger'
  return 'badge bg-secondary'
}

onMounted(async () => {
  await loadBookings()
})
</script>

<template>
  <div class="container-fluid py-4">
    <div class="mb-4">
      <h4 class="fw-bold">My Bookings</h4>
      <p class="text-muted">View and manage your examination bookings.</p>
    </div>

    <div v-if="message" class="alert alert-success alert-dismissible">
      {{ message }}
      <button type="button" class="btn-close" @click="message = ''"></button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="card shadow-sm">
      <div class="card-header bg-white py-3">
        <h5 class="fw-bold mb-0">Examination Bookings</h5>
      </div>

      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-hover mb-0 align-middle">
            <thead class="table-light">
              <tr>
                <th>Booking ID</th>
                <th>Examination</th>
                <th>Course</th>
                <th>Type</th>
                <th>Exam Date</th>
                <th>Time</th>
                <th>Status</th>
                <th class="text-center">Action</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="book in bookings" :key="book.booking_id">
                <td>{{ book.booking_id }}</td>

                <td class="fw-semibold">{{ book.examination.name }}</td>

                <td>{{ book.course_name }}</td>

                <td>
                  <span class="badge bg-secondary">{{ book.examination.exam_type }}</span>
                </td>

                <td>{{ formatDate(book.slot.date) }}</td>

                <td class="small text-muted">
                  {{ book.slot.start_time }} – {{ book.slot.end_time }}
                </td>

                <td>
                  <span :class="statusBadge(book.status)">
                    {{ book.status.charAt(0).toUpperCase() + book.status.slice(1) }}
                  </span>
                </td>

                <td class="text-center">
                  <button
                    v-if="book.status === 'booked'"
                    type="button"
                    class="btn btn-sm btn-outline-danger"
                    :disabled="cancelling === book.booking_id"
                    @click="cancelBooking(book.booking_id)"
                  >
                    <span v-if="cancelling === book.booking_id">
                      <span class="spinner-border spinner-border-sm me-1"></span>
                      Cancelling...
                    </span>
                    <span v-else>Cancel</span>
                  </button>

                  <span v-else class="text-muted small">—</span>
                </td>
              </tr>

              <tr v-if="bookings.length === 0">
                <td colspan="8" class="text-center text-muted py-5">
                  You have no bookings yet.
                  <router-link to="/student/examinations" class="ms-1"
                    >Browse examinations</router-link
                  >
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
