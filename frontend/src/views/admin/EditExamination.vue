<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()

// Store courses
const courses = ref([])

// Examination form
const form = reactive({
    name: '',
    course_id: '',
    exam_type: '',
    duration: '',
    max_marks: '',
    slot_creation_start: '',
    slot_creation_end: '',
    slot_booking_start: '',
    slot_booking_end: '',
    status: ''
})

// Loading
const loading = ref(true)

// Fetch courses
async function fetchCourses() {
    try {
        const response = await api.get('/admin/course')
        courses.value = response.data.course
    } catch (error) {
        console.error(error)
        alert('Unable to fetch courses.')
    }
}


// Format datetime for datetime-local input
function formatDateTime(dateTime) {
    if (!dateTime) return ''

    return dateTime.slice(0, 16)
}


// Fetch examination
async function fetchExamination() {
    try {
        const response = await api.get(
            `/admin/examination/${route.params.examId}`
        )

        const examination = response.data

        form.name = examination.name
        form.course_id = examination.course_id
        form.exam_type = examination.exam_type
        form.duration = examination.duration
        form.max_marks = examination.max_marks

        form.slot_creation_start =
            formatDateTime(examination.slot_creation_start)

        form.slot_creation_end =
            formatDateTime(examination.slot_creation_end)

        form.slot_booking_start =
            formatDateTime(examination.slot_booking_start)

        form.slot_booking_end =
            formatDateTime(examination.slot_booking_end)

        form.status = examination.status

    } catch (error) {
        console.error(error)
        alert(
            error.response?.data?.error ||
            'Unable to fetch examination.'
        )

        router.push('/admin/examinations')
    } finally {
        loading.value = false
    }
}


// Update examination
async function updateExamination() {

    // Validate slot creation dates
    if (
        new Date(form.slot_creation_start) >=
        new Date(form.slot_creation_end)
    ) {
        alert('Slot creation end must be after start.')
        return
    }

    // Validate slot booking dates
    if (
        new Date(form.slot_booking_start) >=
        new Date(form.slot_booking_end)
    ) {
        alert('Slot booking end must be after start.')
        return
    }

    // Booking should start after slot creation
    if (
        new Date(form.slot_booking_start) <
        new Date(form.slot_creation_end)
    ) {
        alert('Booking must start after slot creation ends.')
        return
    }

    // Prepare payload
    const payload = {
        name: form.name,
        course_id: Number(form.course_id),
        exam_type: form.exam_type,
        duration: Number(form.duration),
        max_marks: Number(form.max_marks),
        slot_creation_start: form.slot_creation_start,
        slot_creation_end: form.slot_creation_end,
        slot_booking_start: form.slot_booking_start,
        slot_booking_end: form.slot_booking_end
    }

    try {
        const response = await api.put(
            `/admin/examination/${route.params.examId}`,
            payload,
            {
                withCredentials: true
            }
        )

        alert(
            response.data.message ||
            'Examination updated successfully.'
        )

        router.push('/admin/examinations')

    } catch (error) {
        console.error(error)

        alert(
            error.response?.data?.error ||
            'Unable to update examination.'
        )
    }
}


// Fetch data when page loads
onMounted(async () => {
    await fetchCourses()
    await fetchExamination()
})
</script>


<template>

    <div class="container py-4">

        <!-- Heading -->
        <div class="mb-4">

            <h3 class="fw-bold">
                Edit Examination
            </h3>

            <p class="text-muted">
                Update examination details and schedule.
            </p>

        </div>


        <!-- Loading -->
        <div v-if="loading" class="text-center py-5">

            <div class="spinner-border"></div>

            <p class="text-muted mt-2">
                Loading examination...
            </p>

        </div>


        <!-- Form -->
        <div v-else class="card shadow-sm">

            <div class="card-body p-4">

                <form @submit.prevent="updateExamination">


                    <!-- Examination Name -->
                    <div class="mb-3">

                        <label class="form-label fw-semibold">
                            Examination Name
                        </label>

                        <input
                            type="text"
                            class="form-control"
                            v-model="form.name"
                            required
                        />

                    </div>


                    <!-- Course -->
                    <div class="mb-3">

                        <label class="form-label fw-semibold">
                            Course
                        </label>

                        <select
                            class="form-select"
                            v-model="form.course_id"
                            required
                        >

                            <option value="" disabled>
                                Select Course
                            </option>

                            <option
                                v-for="course in courses"
                                :key="course.id"
                                :value="course.id"
                            >
                                {{ course.name }} ({{ course.code }})
                            </option>

                        </select>

                    </div>


                    <!-- Examination Type -->
                    <div class="mb-3">

                        <label class="form-label fw-semibold">
                            Examination Type
                        </label>

                        <select
                            class="form-select"
                            v-model="form.exam_type"
                            required
                        >

                            <option value="" disabled>
                                Select Examination Type
                            </option>

                            <option value="viva">
                                Viva
                            </option>

                            <option value="practical">
                                Practical
                            </option>

                            <option value="project_demo">
                                Project Demo
                            </option>

                            <option value="assessment">
                                Assessment
                            </option>

                        </select>

                    </div>


                    <!-- Duration and Marks -->
                    <div class="row">

                        <div class="col-md-6 mb-3">

                            <label class="form-label fw-semibold">
                                Duration (Minutes)
                            </label>

                            <input
                                type="number"
                                class="form-control"
                                v-model="form.duration"
                                min="1"
                                required
                            />

                        </div>


                        <div class="col-md-6 mb-3">

                            <label class="form-label fw-semibold">
                                Maximum Marks
                            </label>

                            <input
                                type="number"
                                class="form-control"
                                v-model="form.max_marks"
                                min="1"
                                required
                            />

                        </div>

                    </div>


                    <hr class="my-4" />


                    <!-- Slot Creation -->
                    <h5 class="fw-semibold mb-3">
                        Slot Creation Period
                    </h5>

                    <p class="text-muted small">
                        Define when examiners can create examination slots.
                    </p>


                    <div class="row">

                        <div class="col-md-6 mb-3">

                            <label class="form-label fw-semibold">
                                Start Date & Time
                            </label>

                            <input
                                type="datetime-local"
                                class="form-control"
                                v-model="form.slot_creation_start"
                                required
                            />

                        </div>


                        <div class="col-md-6 mb-3">

                            <label class="form-label fw-semibold">
                                End Date & Time
                            </label>

                            <input
                                type="datetime-local"
                                class="form-control"
                                v-model="form.slot_creation_end"
                                required
                            />

                        </div>

                    </div>


                    <hr class="my-4" />


                    <!-- Slot Booking -->
                    <h5 class="fw-semibold mb-3">
                        Slot Booking Period
                    </h5>

                    <p class="text-muted small">
                        Define when students can book available examination slots.
                    </p>


                    <div class="row">

                        <div class="col-md-6 mb-3">

                            <label class="form-label fw-semibold">
                                Booking Start Date & Time
                            </label>

                            <input
                                type="datetime-local"
                                class="form-control"
                                v-model="form.slot_booking_start"
                                required
                            />

                        </div>


                        <div class="col-md-6 mb-3">

                            <label class="form-label fw-semibold">
                                Booking End Date & Time
                            </label>

                            <input
                                type="datetime-local"
                                class="form-control"
                                v-model="form.slot_booking_end"
                                required
                            />

                        </div>

                    </div>


                    <hr class="my-4" />


                    <!-- Examination Status -->
                    <div class="mb-4">

                        <h5 class="fw-semibold mb-2">

                            <i class="bi bi-activity me-2"></i>

                            Examination Status

                        </h5>

                        <p class="text-muted small">
                            Current status of the examination.
                        </p>


                        <button
                            type="button"
                            class="btn btn-outline-primary"
                            disabled
                        >

                            <i class="bi bi-info-circle me-1"></i>

                            {{ form.status }}

                        </button>

                    </div>


                    <!-- Buttons -->
                    <div class="d-flex gap-2">

                        <button
                            type="submit"
                            class="btn btn-primary"
                        >
                            Update Examination
                        </button>


                        <button
                            type="button"
                            class="btn btn-outline-secondary"
                            @click="router.push('/admin/examinations')"
                        >
                            Cancel
                        </button>

                    </div>

                </form>

            </div>

        </div>

    </div>

</template>