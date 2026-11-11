
<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useRouter } from 'vue-router'

const router = useRouter()

const courses = ref([])
const loading = ref(false)
const errorMessage = ref('')

// Navigate to Create Course
function goToCreateCourse() {
    router.push('/admin/course/create')
}
function editCourse(courseId) {
    router.push(`/admin/course/${courseId}`)
}
// Fetch courses
async function fetchCourse() {

    loading.value = true
    errorMessage.value = ''

    try {
        const response = await api.get('/admin/course')

        courses.value = response.data.course || []

    }
    catch (err) {
        console.error('Error fetching courses:', err)

        if (err.response) {
            const statusCode = err.response.status
            const message = err.response.data.error || err.response.data.message

            if (statusCode === 401 || statusCode === 403) {
                errorMessage.value = 'You are not authorized to view courses.'
            }
            else if (statusCode === 404) {
                errorMessage.value = 'Course API endpoint not found.'
            }
            else if (statusCode === 500) {
                errorMessage.value = 'Server error. Please try again later.'
            }
            else {
                errorMessage.value = message || 'Unable to fetch courses.'
            }
        }
        else {
            errorMessage.value = 'Unable to connect to the server. Check your internet or backend connection.'
        }
    }
    finally {
        loading.value = false
    }
}
async function deleteCourse(courseId) {
    try {
        if (!confirm("Are you sure you want to delete this course?")) {
        return
    }
        const response = await api.delete(
            `/admin/course/${courseId}`
        )

        alert(response.data.message)

        await fetchCourse()

    } catch (error) {
        console.error(error)

        if (error.response) {
            alert(
                error.response.data.error ||
                'Unable to delete course.'
            )
        } else {
            alert('Unable to connect to the server')
        }
    }
}
// Fetch courses when page loads
onMounted(() => {
    fetchCourse()
})
</script>

<template>
    <div class="container-fluid py-3">

        <!-- Page Heading -->
        <div class="mb-4">
            <h3 class="fw-bold">Course Management</h3>
            <p class="text-muted">
                Create and Manage Courses.
            </p>
        </div>

        <!-- Course Table -->
        <div class="card shadow-sm">

            <div class="card-header bg-white d-flex justify-content-between align-items-center">
                <h5 class="mb-0">Course List</h5>

                <button
                    class="btn btn-primary btn-sm"
                    @click="goToCreateCourse"
                >
                    + Create Course
                </button>
            </div>

            <div class="card-body">

                <!-- Loading -->
                <div v-if="loading" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="text-muted mt-2 mb-0">
                        Loading courses...
                    </p>
                </div>

                <!-- Error -->
                <div v-else-if="errorMessage" class="alert alert-danger d-flex justify-content-between align-items-center">
                    <span>{{ errorMessage }}</span>

                    <button
                        class="btn btn-outline-danger btn-sm"
                        @click="fetchCourse"
                    >
                        Retry
                    </button>
                </div>

                <!-- Table -->
                <div v-else class="table-responsive">

                    <table class="table table-hover align-middle">

                        <thead class="table-light">
                            <tr>
                                <th>ID</th>
                                <th>Course Code</th>
                                <th>Course Name</th>
                                <th>Description</th>
                                <th>Status</th>
                                <th>Actions</th>
                            </tr>
                        </thead>

                        <tbody>

                            <tr v-for="item in courses" :key="item.id">
                                <td>{{ item.id }}</td>
                                <td>{{ item.code }}</td>
                                <td>{{ item.name }}</td>
                                <td>{{ item.description }}</td>

                                <td>
                                    <span
                                        class="badge"
                                        :class="item.status === 'active'
                                            ? 'bg-success'
                                            : 'bg-secondary'"
                                    >
                                        {{ item.status }}
                                    </span>
                                </td>

                                <td>
                                    <button class="btn btn-sm btn-outline-primary me-2" @click='editCourse(item.id)'>
                                        Edit
                                    </button>

                                    <button class="btn btn-sm btn-outline-danger" @click="deleteCourse(item.id)">
                                        Delete
                                    </button>
                                </td>
                            </tr>

                            <!-- Empty state -->
                            <tr v-if="courses.length === 0">
                                <td colspan="6" class="text-center text-muted py-4">
                                    No courses found.
                                </td>
                            </tr>

                        </tbody>
                    </table>

                </div>
            </div>
        </div>

    </div>
</template>
