
<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'

const router = useRouter()

const form = reactive({
    name: '',
    code: '',
    description: '',
    status: 'active'
})

async function createCourse() {
    try {
        const response = await api.post('/admin/course', form)

        alert('Course Created Successfully!')

        // Reset form
        form.name = ''
        form.code = ''
        form.description = ''
        form.status = 'active'

    } catch (error) {

        if (error.response) {
            const statusCode = error.response.status
            const message = error.response.data.error || error.response.data.message

            if (statusCode === 409) {
                alert('Conflict: ' + message)
            }
            else if (statusCode === 400) {
                alert('Validation Error: ' + message)
            }
            else {
                alert(message || 'Something went wrong')
            }
        }
        else {
            alert('Unable to connect to the server')
        }
    }
}
</script>

<template>
    <div class="container py-4">

        <!-- Heading -->
        <div class="mb-4">
            <h3 class="fw-bold">Create Course</h3>
            <p class="text-muted">Add a new course to the system.</p>
        </div>

        <!-- Form Card -->
        <div class="card shadow-sm">
            <div class="card-body p-4">

                <form @submit.prevent="createCourse">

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
                            <option value="active">Active</option>
                            <option value="inactive">Inactive</option>
                        </select>
                    </div>

                    <!-- Buttons -->
                    <div class="d-flex gap-2">
                        <button
                            type="submit"
                            class="btn btn-primary"
                        >
                            Create Course
                        </button>

                        <button
                            type="reset"
                            class="btn btn-outline-secondary"
                            @click="Object.assign(form, {
                                name: '',
                                code: '',
                                description: '',
                                status: 'active'
                            })"
                        >
                            Reset
                        </button>
                        <button @click="router.push('/admin/courses')">Back</button>
                    </div>

                </form>

            </div>
        </div>

    </div>
</template>
