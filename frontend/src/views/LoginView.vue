
<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'

const router = useRouter()

const form = reactive({
    username: '',
    password: ''
})

const error = ref('')
const loading = ref(false)

async function handleLogin() {
    error.value = ''
    loading.value = true

    try {
        const res = await api.post('auth/login', form)
        const data = res.data

        localStorage.setItem('access_token', data.access_token)
        localStorage.setItem('user_role', data.role)
        localStorage.setItem('user_id', data.user_id)

        form.password = ''

        if (data.role === 'admin') {
            router.push('/admin/dashboard')
        }
        else if (data.role === 'examiner') {
            router.push('/examiner/dashboard')
        }
        else if (data.role === 'student') {
            router.push('/student/dashboard')
        }
        else {
            error.value = 'Invalid user role.'
        }

    } catch (err) {
        error.value = err.response?.data?.error || 'Login Failed'
    } finally {
        loading.value = false
    }
}
</script>

<template>
    <div class="container-fluid min-vh-100 bg-light">

        <!-- Navbar -->
        <nav class="navbar bg-white border-bottom px-4">
            <div class="container-fluid">
                <router-link to="/" class="navbar-brand fw-bold text-primary">
                    EMP
                </router-link>

                <span class="text-muted">
                    Examination Management Portal
                </span>
            </div>
        </nav>

        <!-- Login Form -->
        <div class="container d-flex justify-content-center align-items-center"
             style="min-height: 85vh">

            <div class="card shadow-sm border-0"
                 style="width: 100%; max-width: 420px">

                <div class="card-header bg-white py-3">
                    <h5 class="mb-0 fw-semibold">Login</h5>
                </div>

                <div class="card-body p-4">

                    <h4 class="fw-semibold mb-1">Welcome Back!</h4>
                    <p class="text-muted mb-4">
                        Enter your credentials to access your dashboard.
                    </p>

                    <form @submit.prevent="handleLogin">

                        <div class="mb-3">
                            <label class="form-label">Username</label>
                            <input
                                type="text"
                                class="form-control"
                                v-model.trim="form.username"
                                placeholder="Enter username"
                                required
                            />
                        </div>

                        <div class="mb-4">
                            <label class="form-label">Password</label>
                            <input
                                type="password"
                                class="form-control"
                                v-model="form.password"
                                placeholder="Enter password"
                                required
                            />
                        </div>

                        <div v-if="error" class="alert alert-danger">
                            {{ error }}
                        </div>

                        <button
                            type="submit"
                            class="btn btn-primary w-100"
                            :disabled="loading"
                        >
                            {{ loading ? 'Logging in...' : 'Login' }}
                        </button>

                    </form>

                </div>

                <div class="card-footer bg-white text-center py-3">
                    <span class="text-muted">New student?</span>
                    <router-link to="/register" class="text-decoration-none ms-1">
                        Register here
                    </router-link>
                </div>

                <div class="text-center pb-3">
                    <router-link to="/" class="text-secondary text-decoration-none">
                        Back to Home
                    </router-link>
                </div>

            </div>

        </div>

    </div>
</template>