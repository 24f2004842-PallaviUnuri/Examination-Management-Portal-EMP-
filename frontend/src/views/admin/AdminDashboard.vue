<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const dashboard = ref({
  total_courses: 0,
  total_examinations: 0,
  total_examiners: 0,
  total_students: 0,
  total_slots: 0,
  total_bookings: 0
})

// Fetch dashboard data
const fetchDashboard = async () => {
  try {
    const response = await api.get('/admin/dashboard')
    dashboard.value = response.data

  } catch (error) {
    console.log("Error fetching dashboard:", error)
  }
}

onMounted(() => {
  fetchDashboard()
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
  </div>
</template>