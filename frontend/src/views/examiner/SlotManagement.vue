<template>
  <div class="container-fluid p-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3 class="fw-bold mb-1">Slot Management</h3>

        <p class="text-muted mb-0">Create and manage examination slots.</p>
      </div>

      <button type="button" class="btn btn-outline-secondary" @click="goBack">
        Back to Dashboard
      </button>
    </div>

    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-if="examination" class="card shadow-sm mb-4">
      <div class="card-header bg-white">
        <h5 class="fw-bold mb-0">Examination Details</h5>
      </div>

      <div class="card-body">
        <div class="row">
          <div class="col-md-4 mb-3">
            <div class="text-muted small">Examination</div>

            <div class="fw-semibold">
              {{ examination.name }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Course</div>

            <div class="fw-semibold">
              {{ examination.course_name }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Status</div>

            <span class="badge" :class="statusClass(examination.status)">
              {{ examination.status }}
            </span>
          </div>
        </div>

        <hr />

        <div class="row">
          <div class="col-md-6">
            <div class="text-muted small">Slot Creation Period</div>

            <div>
              {{ formatDate(examination.slot_creation_start) }}
              -
              {{ formatDate(examination.slot_creation_end) }}
            </div>
          </div>

          <div class="col-md-6">
            <div class="text-muted small">Student Booking Period</div>

            <div>
              {{ formatDate(examination.slot_booking_start) }}
              -
              {{ formatDate(examination.slot_booking_end) }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="d-flex justify-content-between align-items-center mb-3">
      <div>
        <h5 class="fw-bold mb-1">Examination Slots</h5>

        <p class="text-muted small mb-0">Create and manage slots for this examination.</p>
      </div>

      <button
        type="button"
        class="btn btn-primary"
        @click="openCreateForm"
        :disabled="!canManageSlots"
      >
        Create Slot
      </button>
    </div>

    <div v-if="examination && !canManageSlots" class="alert alert-warning">
      Slots can only be created, updated, or deleted during the slot creation period and before
      student booking starts.
    </div>

    <div v-if="showForm" class="card shadow-sm mb-4">
      <div class="card-header bg-white">
        <h5 class="fw-bold mb-0">
          {{ editingSlot ? 'Edit Slot' : 'Create Slot' }}
        </h5>
      </div>

      <div class="card-body">
        <form @submit.prevent="saveSlot">
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="form-label fw-semibold"> Date </label>

              <input v-model="form.date" type="date" class="form-control" required />
            </div>

            <div class="col-md-4 mb-3">
              <label class="form-label fw-semibold"> Start Time </label>

              <input v-model="form.start_time" type="time" class="form-control" required />
            </div>

            <div class="col-md-4 mb-3">
              <label class="form-label fw-semibold"> End Time </label>

              <input v-model="form.end_time" type="time" class="form-control" required />
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label fw-semibold"> Maximum Capacity </label>

              <input
                v-model="form.max_capacity"
                type="number"
                class="form-control"
                min="1"
                required
              />
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label fw-semibold"> Meeting Link </label>

              <input
                v-model="form.meeting_link"
                type="text"
                class="form-control"
                placeholder="Optional"
              />
            </div>
          </div>

          <div class="d-flex gap-2">
            <button type="submit" class="btn btn-primary">
              {{ editingSlot ? 'Update Slot' : 'Create Slot' }}
            </button>

            <button type="button" class="btn btn-outline-secondary" @click="cancelForm">
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-header bg-white">
        <h5 class="fw-bold mb-0">Existing Slots</h5>
      </div>

      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-hover mb-0 align-middle">
            <thead class="table-light">
              <tr>
                <th>Date</th>

                <th>Start Time</th>

                <th>End Time</th>

                <th>Capacity</th>

                <th>Available Seats</th>

                <th>Status</th>

                <th class="text-end">Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="slot in slots" :key="slot.id">
                <td>
                  {{ slot.date }}
                </td>

                <td>
                  {{ slot.start_time }}
                </td>

                <td>
                  {{ slot.end_time }}
                </td>

                <td>
                  {{ slot.max_capacity }}
                </td>

                <td>
                  {{ slot.available_seats }}
                </td>

                <td>
                  <span class="badge" :class="slotStatusClass(slot.status)">
                    {{ slot.status }}
                  </span>
                </td>

                <td class="text-end">
                  <button
                    type="button"
                    class="btn btn-sm btn-outline-primary me-2"
                    @click="editSlot(slot)"
                    :disabled="!canManageSlots"
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    class="btn btn-sm btn-outline-danger"
                    @click="deleteSlot(slot.id)"
                    :disabled="!canManageSlots"
                  >
                    Delete
                  </button>
                </td>
              </tr>

              <tr v-if="slots.length === 0">
                <td colspan="7" class="text-center text-muted py-4">
                  No examination slots have been created.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()

const examId = route.params.exam_id

const examination = ref(null)

const slots = ref([])

const error = ref(null)

const showForm = ref(false)

const editingSlot = ref(null)

const form = ref({
  date: '',
  start_time: '',
  end_time: '',
  max_capacity: '',
  meeting_link: '',
})

const canManageSlots = computed(() => {
  if (!examination.value) {
    return false
  }

  const toInstant = (value) => {
    const [date, time] = value.split('T')
    const [year, month, day] = date.split('-').map(Number)
    const [hour, minute, second = 0] = time.split(':').map(Number)
    return Date.UTC(year, month - 1, day, hour, minute, second) - 330 * 60 * 1000
  }
  const now = Date.now()
  const creationStart = toInstant(examination.value.slot_creation_start)
  const creationEnd = toInstant(examination.value.slot_creation_end)
  const bookingStart = toInstant(examination.value.slot_booking_start)

  return now >= creationStart && now <= creationEnd && now < bookingStart
})

async function loadExamination() {
  try {
    const response = await api.get(`/examiner/examinations/${examId}`)

    examination.value = response.data
  } catch (err) {
    console.error(err)

    error.value = err.response?.data?.message || 'Unable to load examination details.'
  }
}

async function loadSlots() {
  try {
    const response = await api.get(`/examiner/examinations/${examId}/slots`)

    slots.value = response.data.slots || []
  } catch (err) {
    console.error(err)

    error.value = err.response?.data?.message || 'Unable to load examination slots.'
  }
}

function openCreateForm() {
  editingSlot.value = null

  form.value = {
    date: '',
    start_time: '',
    end_time: '',
    max_capacity: '',
    meeting_link: '',
  }

  showForm.value = true
}

function editSlot(slot) {
  editingSlot.value = slot

  form.value = {
    date: slot.date,
    start_time: slot.start_time,
    end_time: slot.end_time,
    max_capacity: slot.max_capacity,
    meeting_link: slot.meeting_link || '',
  }

  showForm.value = true
}

function cancelForm() {
  showForm.value = false

  editingSlot.value = null
}

async function saveSlot() {
  if (
    !form.value.date ||
    !form.value.start_time ||
    !form.value.end_time ||
    !form.value.max_capacity
  ) {
    alert('Please fill all required fields.')

    return
  }

  if (form.value.start_time >= form.value.end_time) {
    alert('End time must be after start time.')

    return
  }

  const payload = {
    date: form.value.date,
    start_time: form.value.start_time,
    end_time: form.value.end_time,
    max_capacity: Number(form.value.max_capacity),
    meeting_link: form.value.meeting_link,
  }

  try {
    if (editingSlot.value) {
      await api.put(`/examiner/slots/${editingSlot.value.id}`, payload)

      alert('Slot updated successfully.')
    } else {
      await api.post(`/examiner/examinations/${examId}/slots`, payload)

      alert('Slot created successfully.')
    }

    cancelForm()

    await loadSlots()
  } catch (err) {
    console.error(err)

    alert(err.response?.data?.message || 'Unable to save slot.')
  }
}

async function deleteSlot(slotId) {
  const confirmed = confirm('Are you sure you want to delete this slot?')

  if (!confirmed) {
    return
  }

  try {
    await api.delete(`/examiner/slots/${slotId}`)

    alert('Slot deleted successfully.')

    await loadSlots()
  } catch (err) {
    console.error(err)

    alert(err.response?.data?.message || 'Unable to delete slot.')
  }
}

function goBack() {
  router.push('/examiner/dashboard')
}

function formatDate(value) {
  if (!value) {
    return '-'
  }

  const [date, time = '00:00:00'] = value.split('T')
  const [year, month, day] = date.split('-').map(Number)
  const [hour, minute, second = 0] = time.split(':').map(Number)
  const instant = new Date(Date.UTC(year, month - 1, day, hour, minute, second) - 330 * 60 * 1000)
  return instant.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })
}

function statusClass(status) {
  if (status === 'slot_creation') {
    return 'bg-primary'
  }

  if (status === 'booking_open') {
    return 'bg-success'
  }

  if (status === 'closed') {
    return 'bg-secondary'
  }

  if (status === 'completed') {
    return 'bg-dark'
  }

  return 'bg-warning text-dark'
}

function slotStatusClass(status) {
  if (status === 'available') {
    return 'bg-success'
  }

  if (status === 'full') {
    return 'bg-warning text-dark'
  }

  if (status === 'cancelled') {
    return 'bg-danger'
  }

  if (status === 'completed') {
    return 'bg-secondary'
  }

  return 'bg-secondary'
}

onMounted(async () => {
  await loadExamination()

  await loadSlots()
})
</script>
