<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const profile = ref({ username: '', email: '', role: '', account_status: '' })
const form = ref({ username: '', email: '', password: '' })
const message = ref('')
const error = ref('')
const loading = ref(true)
const saving = ref(false)
const editMode = ref(false)

async function loadProfile() {
    try {
        loading.value = true
        const response = await api.get('/student/profile')
        profile.value = response.data
        form.value.username = response.data.username
        form.value.email = response.data.email
        form.value.password = ''
    } catch (err) {
        error.value = err.response?.data?.error || 'Unable to load profile.'
    } finally {
        loading.value = false
    }
}

async function saveProfile() {
    try {
        saving.value = true
        message.value = ''
        error.value = ''
        const payload = { username: form.value.username, email: form.value.email }
        if (form.value.password) payload.password = form.value.password
        await api.put('/student/profile', payload)
        message.value = 'Profile updated successfully!'
        editMode.value = false
        await loadProfile()
    } catch (err) {
        error.value = err.response?.data?.error || 'Unable to update profile.'
    } finally {
        saving.value = false
    }
}

onMounted(loadProfile)
</script>

<template>
    <div class="container py-4" style="max-width: 640px;">

        <div class="mb-4">
            <h4 class="fw-bold">My Profile</h4>
            <p class="text-muted">View and update your account details.</p>
        </div>

        <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <template v-else>
            <div v-if="message" class="alert alert-success">{{ message }}</div>
            <div v-if="error" class="alert alert-danger">{{ error }}</div>

            <div class="card shadow-sm">
                <div class="card-header bg-white py-3 d-flex justify-content-between align-items-center">
                    <h5 class="mb-0">Account Details</h5>
                    <button
                        v-if="!editMode"
                        class="btn btn-sm btn-outline-primary"
                        @click="editMode = true"
                    >Edit</button>
                    <button
                        v-else
                        class="btn btn-sm btn-outline-secondary"
                        @click="editMode = false; message = ''; error = ''"
                    >Cancel</button>
                </div>

                <div class="card-body">

                    
                    <div v-if="!editMode">
                        <div class="row mb-3">
                            <div class="col-4 text-muted fw-semibold">Username</div>
                            <div class="col-8">{{ profile.username }}</div>
                        </div>
                        <div class="row mb-3">
                            <div class="col-4 text-muted fw-semibold">Email</div>
                            <div class="col-8">{{ profile.email }}</div>
                        </div>
                        <div class="row mb-3">
                            <div class="col-4 text-muted fw-semibold">Role</div>
                            <div class="col-8">
                                <span class="badge bg-info text-dark">{{ profile.role }}</span>
                            </div>
                        </div>
                        <div class="row">
                            <div class="col-4 text-muted fw-semibold">Account Status</div>
                            <div class="col-8">
                                <span :class="profile.account_status === 'active' ? 'badge bg-success' : 'badge bg-danger'">
                                    {{ profile.account_status }}
                                </span>
                            </div>
                        </div>
                    </div>

                    
                    <form v-else @submit.prevent="saveProfile">
                        <div class="mb-3">
                            <label class="form-label fw-semibold">Username</label>
                            <input
                                type="text"
                                class="form-control"
                                v-model="form.username"
                                required
                            />
                        </div>
                        <div class="mb-3">
                            <label class="form-label fw-semibold">Email</label>
                            <input
                                type="email"
                                class="form-control"
                                v-model="form.email"
                                required
                            />
                        </div>
                        <div class="mb-4">
                            <label class="form-label fw-semibold">
                                New Password
                                <span class="text-muted small">(leave blank to keep current)</span>
                            </label>
                            <input
                                type="password"
                                class="form-control"
                                v-model="form.password"
                                placeholder="Enter new password"
                            />
                        </div>
                        <button
                            type="submit"
                            class="btn btn-primary"
                            :disabled="saving"
                        >
                            <span v-if="saving">
                                <span class="spinner-border spinner-border-sm me-1"></span>
                                Saving...
                            </span>
                            <span v-else>Save Changes</span>
                        </button>
                    </form>
                </div>
            </div>

        </template>
    </div>
</template>
