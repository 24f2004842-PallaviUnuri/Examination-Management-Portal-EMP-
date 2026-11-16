<script setup>
import { ref } from 'vue'
import api from '@/services/api'
import { useRouter } from 'vue-router'

const router = useRouter()

const student = ref({
  name: '',
  username: '',
  email: '',
  password: ''
})

const message = ref('')
const error = ref('')

async function registerStudent() {
  message.value = ''
  error.value = ''

  try {
    const response = await api.post('/auth/register', student.value)

    message.value = response.data.message

    student.value = {
      name: '',
      username: '',
      email: '',
      password: ''
    }

    setTimeout(() => {
      router.push('/login')
    }, 1000)

  } catch (err) {
    error.value = err.response?.data?.message || 'Registration failed'
  }
}
</script>

<template>
  <div class="min-vh-100 bg-light">
    <nav class="navbar navbar-dark bg-primary">
      <div class="container">
        <router-link to="/" class="navbar-brand fw-bold">
          <i class="bi bi-book"></i> EMP
        </router-link>
        <span class="h5 text-white mb-0">Examination Management Portal</span>
      </div>
    </nav>

    <div class="container d-flex justify-content-center align-items-center" style="min-height: 85vh">
      <div class="card shadow border-0" style="width: 100%; max-width: 600px">
        <div class="card-header bg-white py-3">
          <h5 class="mb-0 fw-semibold">Student Registration</h5>
        </div>

        <div class="card-body p-4">
          <h4 class="fw-semibold mb-1">Create your student account</h4>
          <p class="text-muted mb-4">Enter your details to register for the portal.</p>

          <form @submit.prevent="registerStudent">

        <div class="mb-3">
          <label class="form-label">Full Name</label>
          <input
            type="text"
            class="form-control"
            v-model="student.name"
            required
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Username</label>
          <input
            type="text"
            class="form-control"
            v-model="student.username"
            required
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Email</label>
          <input
            type="email"
            class="form-control"
            v-model="student.email"
            required
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Password</label>
          <input
            type="password"
            class="form-control"
            v-model="student.password"
            required
          />
        </div>

        <button class="btn btn-primary w-100" type="submit">
          Register
        </button>

          </form>

          <div v-if="message" class="alert alert-success mt-3 mb-0">{{ message }}</div>
          <div v-if="error" class="alert alert-danger mt-3 mb-0">{{ error }}</div>
        </div>

        <div class="card-footer bg-white text-center py-3">
          <span class="text-muted">Already registered?</span>
          <router-link to="/login" class="text-decoration-none ms-1">Login</router-link>
        </div>
        <div class="text-center pb-3">
          <router-link to="/" class="text-secondary text-decoration-none">Back to Home</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

