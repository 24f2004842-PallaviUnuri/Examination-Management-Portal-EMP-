<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter,useRoute } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()

const courses = ref([])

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

async function fetchCourses() {
    try {
        const response = await api.get('/admin/course')
        courses.value = response.data.course
    } catch (error) {
        console.log(error)
        alert('Unable to fetch courses.')
    }
}

async function createExamination() {

    if (form.slot_creation_start >= form.slot_creation_end) {
        alert('Slot creation end must be after start.')
        return
    }

    if (form.slot_booking_start >= form.slot_booking_end) {
        alert('Slot booking end must be after start.')
        return
    }

    const payload = {
        ...form,
        course_id: Number(form.course_id),
        duration_minutes: Number(form.duration),
        max_marks: Number(form.max_marks)
    }

    try {
        const response = await api.post('/admin/examinations', payload, {
            withCredentials: true
        })

        alert(response.data.message || 'Examination created successfully.')

        router.push('/admin/examinations')

    } catch (error) {
        console.error(error)
        alert(error.response?.data?.error || 'Unable to create examination.')
    }
}

onMounted(async () => {
    await fetchCourses()
})
</script>

<template>
    <div class="container py-4">

        
        <div class="mb-4">
            <h3 class="fw-bold">Create Examination</h3>
            <p class="text-muted">
                Schedule a new examination for a course.
            </p>
        </div>

        
        <div class="card shadow-sm">
            <div class="card-body p-4">

                <form @submit.prevent="createExamination">

                    
                    <div class="mb-3">
                        <label class="form-label fw-semibold">
                            Examination Name
                        </label>

                        <input type="text" class="form-control" v-model="form.name" placeholder="Enter examination name"
                            required />
                    </div>

                    
                    <div class="mb-3">
                        <label class="form-label fw-semibold">
                            Course
                        </label>

                        <select class="form-select" v-model="form.course_id" required>
                            <option value="" disabled>
                                Select Course
                            </option>

                            <option v-for="course in courses" :key="course.id" :value="course.id">
                                {{ course.name }} ({{ course.code }})
                            </option>
                        </select>
                    </div>

                    
                    <div class="mb-3">
                        <label class="form-label fw-semibold">
                            Examination Type
                        </label>

                        <select class="form-select" v-model="form.exam_type" required>
                            <option value="" disabled>
                                Select Examination Type
                            </option>

                            <option value="viva">Viva</option>
                            <option value="practical">Practical</option>
                            <option value="project_demo">Project Demo</option>
                            <option value="assessment">Assessment</option>
                        </select>
                    </div>

                    
                    <div class="row">

                        <div class="col-md-6 mb-3">
                            <label class="form-label fw-semibold">
                                Duration (Minutes)
                            </label>

                            <input type="number" class="form-control" v-model="form.duration" min="1"
                                placeholder="Example: 60" required />
                        </div>

                        <div class="col-md-6 mb-3">
                            <label class="form-label fw-semibold">
                                Maximum Marks
                            </label>

                            <input type="number" class="form-control" v-model="form.max_marks" min="1"
                                placeholder="Example: 100" required />
                        </div>

                    </div>

                    <hr class="my-4" />

                    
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

                            <input type="datetime-local" class="form-control" v-model="form.slot_creation_start"
                                required />
                        </div>

                        <div class="col-md-6 mb-3">
                            <label class="form-label fw-semibold">
                                End Date & Time
                            </label>

                            <input type="datetime-local" class="form-control" v-model="form.slot_creation_end"
                                required />
                        </div>

                    </div>

                    <hr class="my-4" />

                    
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

                            <input type="datetime-local" class="form-control" v-model="form.slot_booking_start"
                                required />
                        </div>

                        <div class="col-md-6 mb-3">
                            <label class="form-label fw-semibold">
                                Booking End Date & Time
                            </label>

                            <input type="datetime-local" class="form-control" v-model="form.slot_booking_end"
                                required />
                        </div>

                    </div>

                    <hr class="my-4" />

                    <hr class="my-4" />

                    <div class="mb-4">
                        <h5 class="fw-semibold mb-2">
                            <i class="bi bi-activity me-2"></i>
                            Examination Status
                        </h5>

                        <p class="text-muted small">
                            Current status of the examination.
                        </p>

                        <button class="btn btn-outline-primary">
                            <i class="bi bi-info-circle me-1"></i>
                            {{ examination?.status }}
                        </button>
                    </div>

                    
                    <div class="d-flex gap-2">

                        <button type="submit" class="btn btn-primary">
                            Create Examination
                        </button>

                        <button type="button" class="btn btn-outline-secondary"
                            @click="router.push('/admin/examinations')">
                            Cancel
                        </button>

                    </div>

                </form>

            </div>
        </div>

    </div>
</template>
