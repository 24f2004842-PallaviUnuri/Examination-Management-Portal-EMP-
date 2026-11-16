<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'

const router = useRouter()

const examinations = ref([])
const courses = ref([])

const loading = ref(false)
const error = ref('')

const search = ref('')
const courseId = ref('')
const examType = ref('')

const fetchExaminations = async () => {
  loading.value = true
  error.value = ''

  try {
    const params = {}

    if (search.value.trim()) {
      params.search = search.value.trim()
    }

    if (courseId.value) {
      params.course_id = courseId.value
    }

    if (examType.value) {
      params.exam_type = examType.value
    }

    const response = await api.get('/student/examinations', {
      params: params,
    })

    examinations.value = response.data.examinations || []
  } catch (err) {
    console.error('Failed to fetch examinations:', err)

    error.value = err.response?.data?.error || 'Unable to fetch available examinations.'
  } finally {
    loading.value = false
  }
}

const availableCourses = computed(() => {
  const courseMap = new Map()

  examinations.value.forEach((examination) => {
    if (examination.course) {
      courseMap.set(examination.course.id, examination.course)
    }
  })

  return Array.from(courseMap.values())
})

const formatDateTime = (dateTime) => {
  if (!dateTime) return '—'

  return new Date(dateTime).toLocaleString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit'
  })
}

const viewSlots = (examId) => {
  router.push(`/student/examinations/${examId}/slots`)
}

watch(
  [search, courseId, examType],
  () => {
    fetchExaminations()
  },
  { deep: true },
)

onMounted(() => {
  fetchExaminations()
})
</script>

<template>
  <div class="container-fluid p-4">
    <div class="mb-4">
      <h3 class="fw-bold">Available Examinations</h3>

      <p class="text-muted">View examinations currently available for booking.</p>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-3 align-items-end">
          <div class="col-md-5">
            <label class="form-label fw-semibold"> Search Examination </label>

            <input
              type="text"
              class="form-control"
              placeholder="Search by examination name..."
              v-model="search"
            />
          </div>

          <div class="col-md-3">
            <label class="form-label fw-semibold"> Course </label>

            <select class="form-select" v-model="courseId">
              <option value="">All Courses</option>

              <option v-for="course in courses" :key="course.id" :value="course.id">
                {{ course.code }} - {{ course.name }}
              </option>
            </select>
          </div>

          <div class="col-md-3">
            <label class="form-label fw-semibold"> Examination Type </label>

            <select class="form-select" v-model="examType">
              <option value="">All Types</option>

              <option value="viva">Viva</option>

              <option value="practical">Practical</option>

              <option value="project_demo">Project Demo</option>

              <option value="assessment">Assessment</option>
            </select>
          </div>

          <div class="col-md-1">
            <button
              type="button"
              class="btn btn-outline-secondary w-100"
              @click="resetFilters"
              title="Reset filters"
            >
              Reset
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border" role="status"></div>

      <p class="text-muted mt-2">Loading examinations...</p>
    </div>

    <div v-else-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-else>
      <div class="mb-3">
        <span class="text-muted">
          {{ examinations.length }}
          examination{{ examinations.length !== 1 ? 's' : '' }} found
        </span>
      </div>

      <div v-if="examinations.length === 0" class="alert alert-info">
        No examinations are currently available for booking.
      </div>

      <div v-else class="row g-4">
        <div v-for="examination in examinations" :key="examination.id" class="col-md-6 col-lg-4">
          <div class="card h-100 shadow-sm">
            <div class="card-body d-flex flex-column">
              <h5 class="card-title fw-bold">
                {{ examination.name }}
              </h5>

              <p class="text-muted mb-3">
                {{ examination.course.code }}
                -
                {{ examination.course.name }}
              </p>

              <div class="mb-2">
                <strong>Type:</strong>
                {{ examination.exam_type }}
              </div>

              <div class="mb-2">
                <strong>Duration:</strong>
                {{ examination.duration }} minutes
              </div>

              <div class="mb-3">
                <strong>Maximum Marks:</strong>
                {{ examination.max_marks }}
              </div>

              <div class="border-top pt-3 mb-3">
                <div class="small mb-1">
                  <strong>Booking Opens:</strong>
                  {{ formatDateTime(examination.slot_booking_start) }}
                </div>

                <div class="small">
                  <strong>Booking Closes:</strong>
                  {{ formatDateTime(examination.slot_booking_end) }}
                </div>
              </div>

              <div class="mb-3">
                <span class="badge bg-success"> Booking Open </span>
              </div>

              <div class="mt-auto">
                <button
                  type="button"
                  class="btn btn-primary w-100"
                  @click="viewSlots(examination.id)"
                >
                  View Available Slots
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
