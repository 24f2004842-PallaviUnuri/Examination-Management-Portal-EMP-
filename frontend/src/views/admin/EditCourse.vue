<script setup>
import { ref, onMounted, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '@/services/api'

const router = useRouter()
const route = useRoute()

const form = reactive({
    name: '',
    code: '',
    description: '',
    status: 'active'
})

// Fetch Course
async function fetchCourse() {
    try {
        const response = await api.get(
            `/admin/course/${route.params.courseId}`
        )

        const course = response.data.course

        form.name = course.name
        form.code = course.code
        form.description = course.description
        form.status = course.status

    } catch (error) {
        console.error(error)
        alert('Unable to fetch course.')
    }
}


// Update Course
async function updateCourse() {

    const payload = {
        name: form.name,
        code: form.code,
        description: form.description,
        status: form.status
    }

    try {
        const response = await api.put(
            `/admin/course/${route.params.courseId}`,
            payload,
            {
                withCredentials: true
            }
        )

        alert(response.data.message || 'Course Updated Successfully!')

        router.push('/admin/courses')

    } catch (error) {

        if (error.response) {

            const statusCode = error.response.status

            const message =
                error.response.data.error ||
                error.response.data.message

            if (statusCode === 409) {
                alert('Conflict: ' + message)
            }
            else if (statusCode === 400) {
                alert('Validation Error: ' + message)
            }
            else if (statusCode === 404) {
                alert('Course not found.')
            }
            else {
                alert(message || 'Something went wrong')
            }

        } else {
            alert('Unable to connect to the server')
        }
    }
}



onMounted(async () => {
    await fetchCourse()
})
</script>


<template>
    <div class="container py-4">

        <!-- Heading -->
        <div class="mb-4">
            <h3 class="fw-bold">Edit Course</h3>

            <p class="text-muted">
                Update the course details.
            </p>
        </div>


        <!-- Form Card -->
        <div class="card shadow-sm">
            <div class="card-body p-4">

                <form @submit.prevent="updateCourse">

                    <!-- Course Name -->
                    <div class="mb-3">

                        <label class="form-label fw-semibold">
                            Course Name
                        </label>

                        <input
                            type="text"
                            class="form-control"
                            v-model="form.name"
                            placeholder="Enter course name"
                            required
                        />

                    </div>


                    <!-- Course Code -->
                    <div class="mb-3">

                        <label class="form-label fw-semibold">
                            Course Code
                        </label>

                        <input
                            type="text"
                            class="form-control"
                            v-model="form.code"
                            placeholder="Example: BS2002"
                            required
                        />

                    </div>


                    <!-- Description -->
                    <div class="mb-3">

                        <label class="form-label fw-semibold">
                            Description
                        </label>

                        <textarea
                            class="form-control"
                            v-model="form.description"
                            rows="3"
                            placeholder="Enter course description"
                        ></textarea>

                    </div>


                    <!-- Status -->
                    <div class="mb-4">

                        <label class="form-label fw-semibold">
                            Course Status
                        </label>

                        <select
                            class="form-select"
                            v-model="form.status"
                            required
                        >

                            <option value="active">
                                Active
                            </option>

                            <option value="inactive">
                                Inactive
                            </option>

                        </select>

                    </div>


                    <!-- Buttons -->
                    <div class="d-flex gap-2">

                        <button
                            type="submit"
                            class="btn btn-primary"
                        >
                            Update Course
                        </button>


                       

                        <button
                            type="button"
                            class="btn btn-secondary"
                            @click="router.push('/admin/courses')"
                        >
                            Back
                        </button>

                    </div>

                </form>

            </div>
        </div>

    </div>
</template>