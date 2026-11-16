<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const studentName = ref('Student')
const upcomingExams = ref([])

const formatDate = (date) => {
    if (!date) return '—'
    const value = /^\d{4}-\d{2}-\d{2}$/.test(date) ? new Date(`${date}T00:00:00`) : new Date(date)
    return value.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

const dashboard = ref({
    total_examinations: 0,
    upcoming_examinations: 0,
    completed_examinations: 0,
    active_bookings: 0
})

onMounted(async () => {
    try {
        const response = await api.get('/student/dashboard')
        studentName.value = response.data.name || 'Student'
        dashboard.value = {
            total_examinations: response.data.total_examinations || 0,
            upcoming_examinations: response.data.upcoming_examinations || 0,
            completed_examinations: response.data.completed_examinations || 0,
            active_bookings: response.data.active_bookings || 0
        }
    } catch (error) {
        console.log('Dashboard loading failed:', error)
    }

    try {
        const res = await api.get('/student/upcoming')
        upcomingExams.value = res.data.upcoming_examinations || []
    } catch (error) {
        console.log('Upcoming exams loading failed:', error)
    }
})
</script>

<template>
    <div>

        
        <div class="mb-4">
            <h3 class="fw-bold">Welcome, {{ studentName }}!</h3>
            <p class="text-muted">
                Here is an overview of your examinations and bookings.
            </p>
        </div>

        
        <div class="row g-3">

            <div class="col-md-3">
                <div class="card shadow-sm border-0">
                    <div class="card-body">
                        <h6 class="text-muted">Total Examinations</h6>
                        <h2 class="fw-bold text-primary">
                            {{ dashboard.total_examinations }}
                        </h2>
                    </div>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow-sm border-0">
                    <div class="card-body">
                        <h6 class="text-muted">Upcoming Examinations</h6>
                        <h2 class="fw-bold text-warning">
                            {{ dashboard.upcoming_examinations }}
                        </h2>
                    </div>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow-sm border-0">
                    <div class="card-body">
                        <h6 class="text-muted">Completed Examinations</h6>
                        <h2 class="fw-bold text-success">
                            {{ dashboard.completed_examinations }}
                        </h2>
                    </div>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow-sm border-0">
                    <div class="card-body">
                        <h6 class="text-muted">Active Bookings</h6>
                        <h2 class="fw-bold text-info">
                            {{ dashboard.active_bookings }}
                        </h2>
                    </div>
                </div>
            </div>

        </div>

        
        <div class="card shadow-sm border-0 mt-4">

            <div class="card-header bg-white py-3">
                <h5 class="mb-0">Upcoming Examinations</h5>
            </div>

            <div v-if="upcomingExams.length === 0" class="card-body text-center py-5">
                <p class="text-muted mb-0">No upcoming examinations scheduled.</p>
            </div>

            <div v-else class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover align-middle mb-0">
                        <thead class="table-light">
                            <tr>
                                <th>Examination</th>
                                <th>Course</th>
                                <th>Type</th>
                                <th>Date</th>
                                <th>Time</th>
                                <th>Examiner</th>
                                <th>Meeting Link</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="exam in upcomingExams" :key="exam.booking_id">
                                <td class="fw-semibold">{{ exam.examination }}</td>
                                <td>{{ exam.course }}</td>
                                <td><span class="badge bg-secondary">{{ exam.exam_type }}</span></td>
                                <td>{{ formatDate(exam.date) }}</td>
                                <td class="small text-muted">{{ exam.start_time }} - {{ exam.end_time }}</td>
                                <td>{{ exam.examiner }}</td>
                                <td>
                                    <a v-if="exam.meeting_link" :href="exam.meeting_link" target="_blank" class="btn btn-sm btn-outline-primary">Join</a>
                                    <span v-else class="text-muted small">-</span>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

        </div>

    </div>
</template>
