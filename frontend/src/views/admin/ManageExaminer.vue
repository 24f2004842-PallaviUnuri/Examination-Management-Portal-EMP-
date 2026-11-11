<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()

const examId = route.params.examId

const examiners = ref([])
const assignedExaminers = ref([])
const selectedExaminer = ref('')
const errorMessage = ref('')
const successMessage = ref('')
const loading = ref(false)


// ============================================================
// Fetch all examiners
// ============================================================

async function fetchExaminers() {
    try {
        const response = await api.get('/admin/examiners')

        examiners.value = response.data.examiner || []

    } catch (error) {
        console.error(error)

        errorMessage.value =
            error.response?.data?.message ||
            'Unable to fetch examiners.'
    }
}


// ============================================================
// Fetch examiners assigned to this examination
// ============================================================

async function fetchAssignedExaminers() {
    try {
        const response = await api.get(
            `/admin/examinations/${examId}/examiners`
        )

        assignedExaminers.value =
            response.data.examiners || []

    } catch (error) {
        console.error(error)

        errorMessage.value =
            error.response?.data?.message ||
            'Unable to fetch assigned examiners.'
    }
}


// ============================================================
// Assign examiner
// ============================================================

async function assignExaminer() {

    if (!selectedExaminer.value) {
        errorMessage.value = 'Please select an examiner.'
        return
    }

    errorMessage.value = ''
    successMessage.value = ''
    loading.value = true

    try {

        const response = await api.post(
            `/admin/examinations/${examId}/examiners`,
            {
                examiner_id: Number(selectedExaminer.value)
            }
        )

        successMessage.value =
            response.data.message ||
            'Examiner assigned successfully.'

        selectedExaminer.value = ''

        await fetchAssignedExaminers()

    } catch (error) {

        console.error(error)

        errorMessage.value =
            error.response?.data?.message ||
            'Unable to assign examiner.'

    } finally {
        loading.value = false
    }
}


// ============================================================
// Remove examiner
// ============================================================

async function removeExaminer(examinerId) {

    if (!confirm('Are you sure you want to remove this examiner?')) {
        return
    }

    errorMessage.value = ''
    successMessage.value = ''

    try {

        const response = await api.delete(
            `/admin/examinations/${examId}/examiners/${examinerId}`
        )

        successMessage.value =
            response.data.message ||
            'Examiner removed successfully.'

        await fetchAssignedExaminers()

    } catch (error) {

        console.error(error)

        errorMessage.value =
            error.response?.data?.message ||
            'Unable to remove examiner.'
    }
}


// ============================================================
// Go back
// ============================================================

function goBack() {
    router.push('/admin/examinations')
}


// ============================================================
// Page load
// ============================================================

onMounted(async () => {
    await fetchExaminers()
    await fetchAssignedExaminers()
})
</script>


<template>

    <div class="container-fluid py-3">

        <!-- Page Header -->
        <div class="mb-4">

            <button
                class="btn btn-sm btn-outline-secondary mb-3"
                @click="goBack"
            >
                ← Back
            </button>

            <h3 class="fw-bold">
                Manage Examiners
            </h3>

            <p class="text-muted">
                Assign examiners to this examination.
            </p>

        </div>


        <!-- Success Message -->
        <div
            v-if="successMessage"
            class="alert alert-success"
        >
            {{ successMessage }}
        </div>


        <!-- Error Message -->
        <div
            v-if="errorMessage"
            class="alert alert-danger"
        >
            {{ errorMessage }}
        </div>


        <!-- Assign Examiner -->
        <div class="card shadow-sm mb-4">

            <div class="card-header bg-white">

                <h5 class="mb-0">
                    Assign Examiner
                </h5>

            </div>


            <div class="card-body">

                <div class="row align-items-end">

                    <div class="col-md-8">

                        <label class="form-label">
                            Select Examiner
                        </label>

                        <select
                            v-model="selectedExaminer"
                            class="form-select"
                        >

                            <option value="">
                                Select an examiner
                            </option>

                            <option
                                v-for="examiner in examiners"
                                :key="examiner.id"
                                :value="examiner.id"
                            >
                                {{ examiner.name }}
                                -
                                {{ examiner.email_id }}
                            </option>

                        </select>

                    </div>


                    <div class="col-md-4">

                        <button
                            class="btn btn-primary w-100"
                            @click="assignExaminer"
                            :disabled="loading"
                        >
                            {{ loading ? 'Assigning...' : 'Assign Examiner' }}
                        </button>

                    </div>

                </div>

            </div>

        </div>


        <!-- Assigned Examiners -->
        <div class="card shadow-sm">

            <div class="card-header bg-white">

                <h5 class="mb-0">
                    Assigned Examiners
                </h5>

            </div>


            <div class="card-body">

                <div
                    v-if="assignedExaminers.length === 0"
                    class="text-center text-muted py-4"
                >
                    No examiners assigned to this examination.
                </div>


                <div
                    v-else
                    class="table-responsive"
                >

                    <table class="table table-hover align-middle">

                        <thead class="table-light">

                            <tr>

                                <th>ID</th>
                                <th>Name</th>
                                <th>Email</th>
                                <th>Department</th>
                                <th>Action</th>

                            </tr>

                        </thead>


                        <tbody>

                            <tr
                                v-for="examiner in assignedExaminers"
                                :key="examiner.assignment_id"
                            >

                                <td>
                                    {{ examiner.examiner_id }}
                                </td>

                                <td>
                                    {{ examiner.name }}
                                </td>

                                <td>
                                    {{ examiner.email }}
                                </td>

                                <td>
                                    {{ examiner.department || '-' }}
                                </td>

                                <td>

                                    <button
                                        class="btn btn-sm btn-outline-danger"
                                        @click="removeExaminer(examiner.examiner_id)"
                                    >
                                        Remove
                                    </button>

                                </td>

                            </tr>

                        </tbody>

                    </table>

                </div>

            </div>

        </div>

    </div>

</template>