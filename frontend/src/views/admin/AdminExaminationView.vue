<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useRouter } from 'vue-router'
import ManageRubrics from './ManageRubrics.vue'

const router = useRouter()

const examinations = ref([])
const errorMessage = ref('')


function goToCreateExamination() {
    router.push('/admin/examination/create')
}
// Navigate to Create Examination
function manageRubrics(examID) {
    router.push(`/admin/examination/${examID}/rubrics`)
}
// Navigate to Edit Examination
function EditExamination(examID) {
    router.push(`/admin/examination/${examID}`)
}

// Fetch all examinations
async function fetchExaminations() {
    try {
        const response = await api.get('/admin/examinations')

        examinations.value = response.data.examinations || []

        console.log('Examinations:', examinations.value)

    } catch (err) {
        console.error('Error fetching examinations:', err)
    }
}
// Delete Examination
async function deleteExamination(id) {
    if (!confirm('Are you sure you want to delete this examination?')) {
        return
    }

    try {
        const response = await api.delete(`/admin/examination/${id}`)

        alert(response.data.message)

        fetchExaminations()
    } catch (error) {
        console.error(error)

        alert(
            error.response?.data?.error ||
            'Unable to delete examination.'
        )
    }
}
// examiner allocation
function manageExaminers(examID) {
    router.push(`/admin/examination/${examID}/examiners`)
}
// Fetch examinations when page loads
onMounted(() => {
    fetchExaminations()
})
</script>

<template>
    <div class="container-fluid py-3">

        <div class="mb-4">
            <h3 class="fw-bold">Examination Management</h3>
            <p class="text-muted">Create and Manage Examinations.</p>
        </div>

        <div class="card shadow-sm">

            <div class="card-header bg-white d-flex justify-content-between align-items-center">
                <h5 class="mb-0">Examination List</h5>

                <button class="btn btn-primary btn-sm" @click="goToCreateExamination">
                    + Create Examination
                </button>
            </div>

            <div class="card-body">

                <!-- Error Message -->
                <div v-if="errorMessage" class="alert alert-danger">
                    {{ errorMessage }}
                </div>

                <div v-else class="table-responsive">

                    <table class="table table-hover align-middle">

                        <thead class="table-light">
                            <tr>
                                <th>ID</th>
                                <th>Examination Name</th>
                                <th>Course</th>
                                <th>Type</th>
                                <th>Duration</th>
                                <th>Maximum Marks</th>
                                <th>Status</th>
                                <th>Actions</th>
                            </tr>
                        </thead>

                        <tbody>

                            <tr v-for="item in examinations" :key="item.id">
                                <td>{{ item.id }}</td>
                                <td>{{ item.name }}</td>
                                <td>{{ item.course_name || item.course?.name || '-' }}</td>
                                <td>{{ item.type }}</td>
                                <td>{{ item.duration }} min</td>
                                <td>{{ item.max_marks }}</td>

                                <td>
                                    <span class="badge" :class="{
                                        'bg-secondary': item.status === 'draft',
                                        'bg-info': item.status === 'slot_creation',
                                        'bg-success': item.status === 'booking_open',
                                        'bg-warning text-dark': item.status === 'closed',
                                        'bg-primary': item.status === 'completed'
                                    }">
                                        {{ item.status }}
                                    </span>
                                </td>

                                <td>
                                    <button class="btn btn-sm btn-outline-primary me-2"
                                        @click="EditExamination(item.id)">
                                        Edit</button>


                                    <button class="btn btn-sm btn-outline-danger" @click="deleteExamination(item.id)">
                                        Delete
                                    </button>
                                    <button class="btn btn-sm btn-outline-secondary"
                                        @click="manageRubrics(item.id)">MR</button>

                                    <button class="btn btn-sm btn-outline-secondary me-2"
                                        @click="manageExaminers(item.id)">
                                        Examiners
                                    </button>
                                </td>
                            </tr>

                            <tr v-if="examinations.length === 0">
                                <td colspan="8" class="text-center text-muted py-4">
                                    No examinations found.
                                </td>
                            </tr>

                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</template>