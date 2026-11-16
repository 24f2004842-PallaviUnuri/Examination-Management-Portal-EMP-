<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()

const examination = ref(null)
const slots = ref([])

const loading = ref(false)
const bookingSlotId = ref(null)

const error = ref('')
const success = ref('')

const formatDate = (date) => {
  if (!date) return '—'
  const value = /^\d{4}-\d{2}-\d{2}$/.test(date) ? new Date(`${date}T00:00:00`) : new Date(date)
  return value.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

const hasActiveBooking = () => slots.value.some((slot) => slot.is_booked_by_student)

const slotButtonLabel = (slot) => {
  if (bookingSlotId.value === slot.id) return 'Booking...'
  if (slot.is_booked_by_student) return 'Booked'
  if (hasActiveBooking()) return 'Cancel current booking first'
  if (slot.available_seats <= 0) return 'Full'
  return 'Book Slot'
}

const fetchSlots = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get(`/student/examinations/${route.params.exam_id}/slots`)

    examination.value = response.data.examination
    slots.value = response.data.slots || []
  } catch (err) {
    console.error('Failed to fetch slots:', err)

    error.value = err.response?.data?.error || 'Unable to fetch available slots.'
  } finally {
    loading.value = false
  }
}

const bookSlot = async (slotId) => {
  bookingSlotId.value = slotId
  error.value = ''
  success.value = ''

  try {
    const response = await api.post(`/student/slots/${slotId}/book`)

    success.value = response.data.message || 'Slot booked successfully.'

    await fetchSlots()
  } catch (err) {
    console.error('Failed to book slot:', err)

    error.value = err.response?.data?.error || 'Unable to book this slot.'
  } finally {
    bookingSlotId.value = null
  }
}

const goBack = () => {
  router.push('/student/examinations')
}

onMounted(() => {
  fetchSlots()
})
</script>

<template>
  <div class="container-fluid p-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3 class="fw-bold">Available Examination Slots</h3>

        <p class="text-muted mb-0">Select a slot to book your examination.</p>
      </div>

      <button type="button" class="btn btn-outline-secondary" @click="goBack">
        Back to Examinations
      </button>
    </div>

    <div v-if="examination" class="card shadow-sm mb-4">
      <div class="card-body">
        <h5 class="fw-bold mb-3">
          {{ examination.name }}
        </h5>

        <div class="row">
          <div class="col-md-4">
            <strong>Course:</strong>
            {{ examination.code }}
            -
            {{ examination.exam_name }}
          </div>

          <div class="col-md-4">
            <strong>Type:</strong>
            {{ examination.exam_type }}
          </div>

          <div class="col-md-4">
            <strong>Duration:</strong>
            {{ examination.duration }} minutes
          </div>
        </div>
      </div>
    </div>

    <div v-if="success" class="alert alert-success">
      {{ success }}
    </div>

    <div v-if="hasActiveBooking() && !success" class="alert alert-info">
      You already have a slot for this examination. Cancel that booking from My Bookings if you want
      to choose another slot.
    </div>

    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border" role="status"></div>

      <p class="text-muted mt-2">Loading available slots...</p>
    </div>

    <div v-else-if="slots.length === 0" class="alert alert-info">
      No examination slots are currently available.
    </div>

    <div v-else class="row g-4">
      <div v-for="slot in slots" :key="slot.id" class="col-md-6 col-lg-4">
        <div class="card h-100 shadow-sm">
          <div class="card-body d-flex flex-column">
            <h5 class="fw-bold">
              {{ formatDate(slot.date) }}
            </h5>

            <div class="mb-3">
              <strong>Time:</strong>
              {{ slot.start_time }}
              -
              {{ slot.end_time }}
            </div>

            <div class="mb-2">
              <strong>Examiner:</strong>
              {{ slot.examiner.name }}
            </div>

            <div class="mb-2">
              <strong>Available Seats:</strong>
              {{ slot.available_seats }}
              /
              {{ slot.max_capacity }}
            </div>

            <div class="mb-3">
              <span v-if="slot.is_booked_by_student" class="badge bg-primary"> Booked by you </span>

              <span v-else-if="slot.available_seats > 0" class="badge bg-success"> Available </span>

              <span v-else class="badge bg-danger"> Full </span>
            </div>

            <div v-if="slot.meeting_link" class="mb-3">
              <strong>Meeting:</strong>

              <a :href="slot.meeting_link" target="_blank" class="ms-1"> Join Meeting </a>
            </div>

            <div class="mt-auto">
              <button
                type="button"
                class="btn btn-primary w-100"
                :disabled="
                  slot.available_seats <= 0 ||
                  (hasActiveBooking() && !slot.is_booked_by_student) ||
                  bookingSlotId === slot.id
                "
                @click="bookSlot(slot.id)"
              >
                <span
                  v-if="bookingSlotId === slot.id"
                  class="spinner-border spinner-border-sm me-2"
                ></span>

                {{ slotButtonLabel(slot) }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
