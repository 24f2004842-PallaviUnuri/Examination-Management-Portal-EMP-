<template>
  <div class="container-fluid min-vh-100 bg-light p-0">
    <nav class="navbar navbar-dark bg-dark px-4">
      <div class="container-fluid">
        <router-link to="/examiner/dashboard" class="navbar-brand fw-bold">
          Examination Portal
        </router-link>

        <div class="d-flex align-items-center gap-3 text-white">
          <span class="small">
            Role:
            <strong>Examiner</strong>
          </span>

          <button class="btn btn-outline-light btn-sm" type="button">Notifications</button>

          <button class="btn btn-outline-light btn-sm" type="button">Profile</button>

          <button class="btn btn-danger btn-sm" type="button" @click="logout">Logout</button>
        </div>
      </div>
    </nav>

    <div class="row g-0">
      <aside class="col-md-2 bg-white border-end min-vh-100">
        <div class="p-3">
          <div class="text-muted small fw-semibold mb-2">EXAMINER MENU</div>

          <div class="nav nav-pills flex-column gap-2">
            <router-link
              to="/examiner/dashboard"
              class="nav-link"
              :class="{
                active: $route.path === '/examiner/dashboard',
              }"
            >
              Dashboard
            </router-link>

            <router-link
              to="/examiner/students"
              class="nav-link"
              :class="{
                active: $route.path.startsWith('/examiner/students'),
              }"
            >
              Booked Students
            </router-link>
          </div>
        </div>
      </aside>

      <main class="col-md-10">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function logout() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')

  router.push('/login')
}
</script>
