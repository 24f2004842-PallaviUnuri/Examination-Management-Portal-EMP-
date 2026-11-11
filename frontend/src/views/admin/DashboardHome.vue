
<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

const role = localStorage.getItem('user_role');

if (role !== 'admin') {
  router.push('/login');
}
</script>

<template>
  <div class="d-flex min-vh-100 bg-light">

    <!-- Sidebar -->
    <aside class="bg-primary text-white p-3 d-flex flex-column"
           style="width: 240px;">

      <h4 class="fw-bold p-2 mb-4">
        EMP Admin
      </h4>

      <nav class="nav flex-column gap-2">

        <router-link
          to="/admin/dashboard"
          class="nav-link text-white"
        >
          <i class="bi bi-speedometer2 me-2"></i>
          Dashboard
        </router-link>

        <router-link
          to="/admin/courses"
          class="nav-link text-white"
        >
          <i class="bi bi-book me-2"></i>
          Courses
        </router-link>

        <router-link
          to="/admin/examinations"
          class="nav-link text-white"
        >
          <i class="bi bi-file-earmark-text me-2"></i>
          Examinations
        </router-link>

        <router-link
          to="/admin/examiners"
          class="nav-link text-white"
        >
          <i class="bi bi-person-badge me-2"></i>
          Examiners
        </router-link>

        <router-link
          to="/admin/students"
          class="nav-link text-white"
        >
          <i class="bi bi-people me-2"></i>
          Students
        </router-link>

        <router-link
          to="/admin/reports"
          class="nav-link text-white"
        >
          <i class="bi bi-bar-chart me-2"></i>
          Reports
        </router-link>

        <router-link
          to="/admin/slots"
          class="nav-link text-white"
        >
          <i class="bi bi-calendar3 me-2"></i>
          All Slots
        </router-link>

        <router-link
          to="/admin/bookings"
          class="nav-link text-white"
        >
          <i class="bi bi-bookmark-check me-2"></i>
          All Bookings
        </router-link>

        <router-link
          to="/admin/history"
          class="nav-link text-white"
        >
          <i class="bi bi-clock-history me-2"></i>
          History
        </router-link>

      </nav>

      <!-- Bottom Links -->
      <div class="nav flex-column gap-2 mt-auto">


        <button
          class="nav-link text-white btn btn-link p-0 text-start w-100"
          @click="logout"
        >
          <i class="bi bi-box-arrow-right me-2"></i>
          Logout
        </button>

      </div>

    </aside>

    <!-- Main Content -->
    <main class="flex-grow-1">

      <!-- Topbar -->
      <header class="bg-white p-3 border-bottom d-flex justify-content-between align-items-center">

        <h5 class="fw-bold mb-0">
          Admin Dashboard
        </h5>

        <span class="text-secondary">
          <i class="bi bi-shield-lock me-1"></i>
          Administrator
        </span>

      </header>

      <!-- Page Content -->
      <section class="p-4">

        <router-view />

      </section>

    </main>

  </div>
</template>

