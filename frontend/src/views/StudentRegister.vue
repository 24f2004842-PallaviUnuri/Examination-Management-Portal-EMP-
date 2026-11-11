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
  <div class="container mt-5">
    <div class="card p-4 mx-auto" style="max-width: 450px">

      <h3 class="text-center mb-4">Student Registration</h3>

      <form @submit.prevent="registerStudent">

        <div class="mb-3">
          <label>Full Name</label>
          <input
            type="text"
            class="form-control"
            v-model="student.name"
            required
          />
        </div>

        <div class="mb-3">
          <label>Username</label>
          <input
            type="text"
            class="form-control"
            v-model="student.username"
            required
          />
        </div>

        <div class="mb-3">
          <label>Email</label>
          <input
            type="email"
            class="form-control"
            v-model="student.email"
            required
          />
        </div>

        <div class="mb-3">
          <label>Password</label>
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

      <p class="text-success mt-3">{{ message }}</p>
      <p class="text-danger">{{ error }}</p>

      <div class="text-center mt-3">
        Already registered?
        <router-link to="/login">Login</router-link>
      </div>

    </div>
  </div>
</template>

