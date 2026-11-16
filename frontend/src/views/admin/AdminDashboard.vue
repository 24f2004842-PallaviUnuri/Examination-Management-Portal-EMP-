<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import api from '@/services/api'
import { createParticipationChart, createPassFailChart, createBookingsByExamChart } from '@/chart'

const dashboard = ref({
  total_courses: 0,
  recent_courses: [],
  total_examinations: 0,
  total_examiners: 0,
  total_students: 0,
  total_slots: 0,
  total_bookings: 0,
  monthly_participation: [],
  pass_fail: { pass: 0, fail: 0 },
  pass_threshold_percent: 40,
  bookings_by_exam: []
})
const participationCanvas = ref(null)
const resultsCanvas = ref(null)
const bookingsCanvas = ref(null)
let participationChart
let resultsChart
let bookingsChart

const renderCharts = async () => {
  await nextTick()
  if (!participationCanvas.value || !resultsCanvas.value || !bookingsCanvas.value) return
  participationChart?.destroy()
  resultsChart?.destroy()
  bookingsChart?.destroy()
  participationChart = createParticipationChart(participationCanvas.value, dashboard.value.monthly_participation)
  resultsChart = createPassFailChart(resultsCanvas.value, dashboard.value.pass_fail)
  bookingsChart = createBookingsByExamChart(bookingsCanvas.value, dashboard.value.bookings_by_exam)
}

const fetchDashboard = async () => {
  try {
    const response = await api.get('/admin/dashboard')
    dashboard.value = response.data
    await renderCharts()

  } catch (error) {
    console.log("Error fetching dashboard:", error)
  }
}

onMounted(() => {
  fetchDashboard()
})

onBeforeUnmount(() => {
  participationChart?.destroy()
  resultsChart?.destroy()
  bookingsChart?.destroy()
})
</script>

<template>
  <div class="container-fluid py-4">

    <h3 class="fw-bold">Admin Dashboard</h3>
    <p class="text-muted">Overview of the Examination Management Portal</p>

    <div class="row g-4">

      <div class="col-12 col-sm-6 col-xl-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <p>Total Courses</p>
            <h2>{{ dashboard.total_courses }}</h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <p>Total Examinations</p>
            <h2>{{ dashboard.total_examinations }}</h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <p>Total Examiners</p>
            <h2>{{ dashboard.total_examiners }}</h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <p>Total Students</p>
            <h2>{{ dashboard.total_students }}</h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <p>Total Slots</p>
            <h2>{{ dashboard.total_slots }}</h2>
          </div>
        </div>
      </div>

      <div class="col-12 col-sm-6 col-xl-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <p>Total Bookings</p>
            <h2>{{ dashboard.total_bookings }}</h2>
          </div>
        </div>
      </div>

    </div>

    <div class="row g-4 mt-1">
      <div class="col-12 col-xl-7">
        <div class="card shadow-sm h-100">
          <div class="card-body">
            <h5 class="card-title fw-semibold">Monthly Exam Participation</h5>
            <p class="text-muted small mb-3">Student bookings over the last six months</p>
            <div class="chart-container"><canvas ref="participationCanvas" aria-label="Monthly student bookings line chart" role="img"></canvas></div>
          </div>
        </div>
      </div>
      <div class="col-12 col-xl-5">
        <div class="card shadow-sm h-100">
          <div class="card-body">
            <h5 class="card-title fw-semibold">Pass / Fail Results</h5>
            <p class="text-muted small mb-3">Completed evaluations · pass at {{ dashboard.pass_threshold_percent }}% or above</p>
            <div class="chart-container"><canvas ref="resultsCanvas" aria-label="Pass and fail results doughnut chart" role="img"></canvas></div>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-4 mt-1">
      <div class="col-12">
        <div class="card shadow-sm">
          <div class="card-body">
            <h5 class="card-title fw-semibold">Bookings by Exam</h5>
            <div class="chart-container"><canvas ref="bookingsCanvas" aria-label="Bookings by exam horizontal bar chart" role="img"></canvas></div>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-4 mt-1">
      <div class="col-12">
        <div class="card shadow-sm">
          <div class="card-header bg-white d-flex justify-content-between align-items-center">
            <h5 class="card-title fw-semibold mb-0">Recently Added Courses</h5>
            <router-link to="/admin/courses" class="btn btn-sm btn-outline-primary">All courses</router-link>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>ID</th>
                    <th>Course Code</th>
                    <th>Course Name</th>
                    <th>Description</th>
                    <th>Status</th>
                    <th>Navigation</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="course in dashboard.recent_courses" :key="course.id">
                    <td>{{ course.id }}</td>
                    <td>{{ course.code }}</td>
                    <td>{{ course.name }}</td>
                    <td>{{ course.description || '-' }}</td>
                    <td>
                      <span class="badge" :class="course.status === 'active' ? 'bg-success' : 'bg-secondary'">
                        {{ course.status }}
                      </span>
                    </td>
                    <td>
                      <router-link :to="`/admin/course/${course.id}`" class="btn btn-sm btn-outline-primary">Open course</router-link>
                    </td>
                  </tr>
                  <tr v-if="dashboard.recent_courses.length === 0">
                    <td colspan="6" class="text-center text-muted py-4">No courses found.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chart-container {
  position: relative;
  min-height: 280px;
}
</style>
