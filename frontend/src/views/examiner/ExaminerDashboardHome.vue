<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'

const router = useRouter()

const dashboard = ref({
  name: '',
  assigned_exams: 0,
  total_slots: 0,
  booked_students: 0,
  pending_evaluations: 0,
})

const examinations = ref([])

const error = ref(null)

async function loadDashboard() {
  try {
    const response = await api.get('/examiner/dashboard')

    dashboard.value = response.data
  } catch (err) {
    console.error(err)

    error.value = err.response?.data?.message || 'Unable to load dashboard data.'
  }
}

async function loadExaminations() {
  try {
    const response = await api.get('/examiner/examinations')

    examinations.value = response.data.examinations || []
  } catch (err) {
    console.error(err)

    error.value = err.response?.data?.message || 'Unable to load assigned examinations.'
  }
}

function manageSlot(examId) {
  router.push(`/examiner/slots/${examId}`)
}

function formatDate(value) {
  if (!value) return '-'
  return new Date(value).toLocaleString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit'
  })
}

function statusClass(status) {
  if (status === 'slot_creation') {
    return 'text-bg-primary'
  }

  if (status === 'booking_open') {
    return 'text-bg-success'
  }

  if (status === 'closed') {
    return 'text-bg-secondary'
  }

  if (status === 'completed') {
    return 'text-bg-dark'
  }

  return 'text-bg-warning'
}

onMounted(async () => {
  await loadDashboard()

  await loadExaminations()
})
</script>

<template>
  <div class="p-4">
    <div class="mb-4">
      <h2 class="fw-bold">Welcome, {{ dashboard.name || 'Examiner' }}!</h2>

      <p class="text-muted mb-0">
        Overview of your assigned examinations and evaluation activities.
      </p>
    </div>

    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div class="row g-4 mb-4">
      <div class="col-12 col-sm-6 col-xl-3">
        <div class="card shadow-sm h-100 border-0">
          <div class="card-body">
            <div class="d-flex align-items-center justify-content-between mb-2">
              <p class="text-muted mb-0">Assigned Exams</p>
              <i class="bi bi-file-earmark-text text-primary fs-4"></i>
            </div>
            <h2 class="fw-bold mb-0 text-primary">
              {{ dashboard.assigned_exams ?? 0 }}
            </h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-3">
        <div class="card shadow-sm h-100 border-0">
          <div class="card-body">
            <div class="d-flex align-items-center justify-content-between mb-2">
              <p class="text-muted mb-0">Total Slots</p>
              <i class="bi bi-calendar3 text-info fs-4"></i>
            </div>
            <h2 class="fw-bold mb-0 text-info">
              {{ dashboard.total_slots || 0 }}
            </h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-3">
        <div class="card shadow-sm h-100 border-0">
          <div class="card-body">
            <div class="d-flex align-items-center justify-content-between mb-2">
              <p class="text-muted mb-0">Booked Students</p>
              <i class="bi bi-people text-success fs-4"></i>
            </div>
            <h2 class="fw-bold mb-0 text-success">
              {{ dashboard.booked_students || 0 }}
            </h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-3">
        <div class="card shadow-sm h-100 border-0">
          <div class="card-body">
            <div class="d-flex align-items-center justify-content-between mb-2">
              <p class="text-muted mb-0">Pending Evaluations</p>
              <i class="bi bi-clipboard-check text-warning fs-4"></i>
            </div>
            <h2 class="fw-bold mb-0 text-warning">
              {{ dashboard.pending_evaluations || 0 }}
            </h2>
          </div>
        </div>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-header bg-white py-3">
        <h5 class="fw-bold mb-0">Assigned Examinations</h5>
      </div>

      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-bordered table-hover mb-0 align-middle">
            <thead class="table-light">
              <tr>
                <th>Course</th>

                <th>Exam Title</th>

                <th>Duration</th>

                <th>Slot Creation</th>

                <th>Student Booking</th>

                <th>Status</th>

                <th class="text-center">Action</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="exam in examinations" :key="exam.id">
                <td>
                  <strong>
                    {{ exam.course_code }}
                  </strong>

                  <div class="text-muted small">
                    {{ exam.course_name }}
                  </div>
                </td>

                <td>
                  {{ exam.name }}
                </td>

                <td>{{ exam.duration }} mins</td>

                <td>
                  <div class="small">
                    {{ formatDate(exam.slot_creation_start) }}
                  </div>

                  <div class="small text-muted">
                    to
                    {{ formatDate(exam.slot_creation_end) }}
                  </div>
                </td>

                <td>
                  <div class="small">
                    {{ formatDate(exam.slot_booking_start) }}
                  </div>

                  <div class="small text-muted">
                    to
                    {{ formatDate(exam.slot_booking_end) }}
                  </div>
                </td>

                <td>
                  <span class="badge" :class="statusClass(exam.status)">
                    {{ exam.status }}
                  </span>
                </td>

                <td class="text-center">
                  <button
                    v-if="exam.status === 'slot_creation'"
                    type="button"
                    class="btn btn-primary btn-sm"
                    @click="manageSlot(exam.id)"
                  >
                    Manage Slots
                  </button>

                  <button
                    v-else
                    type="button"
                    class="btn btn-outline-primary btn-sm"
                    @click="manageSlot(exam.id)"
                  >
                    View
                  </button>
                </td>
              </tr>

              <tr v-if="examinations.length === 0">
                <td colspan="7" class="text-center text-muted py-4">No examinations assigned.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
