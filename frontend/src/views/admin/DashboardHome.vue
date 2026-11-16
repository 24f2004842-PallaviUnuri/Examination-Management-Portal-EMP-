<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const role = localStorage.getItem('user_role');

if (role !== 'admin') {
  router.push('/login');
}

// Sidebar state
const sidebarCollapsed = ref(false);

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value;
}

function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("user_role");
  localStorage.removeItem("user_id");

  router.push('/login');
}
</script>

<template>

  <div class="d-flex min-vh-100 bg-light">

    <!-- SIDEBAR -->
    <aside class="bg-primary text-white p-3 d-flex flex-column sidebar" :class="{ collapsed: sidebarCollapsed }">

      <!-- Logo / Title -->
      <div class="d-flex align-items-center justify-content-between mb-4">

        <h4 v-if="!sidebarCollapsed" class="fw-bold p-2 mb-0">
          EMP Admin
        </h4>

        <!-- Toggle button -->
        <button class="btn btn-primary toggle-btn" @click="toggleSidebar" title="Toggle sidebar">
          <i class="bi" :class="sidebarCollapsed
            ? 'bi-layout-sidebar-inset'
            : 'bi-layout-sidebar'"></i>
        </button>

      </div>


      <!-- NAVIGATION -->
      <nav class="nav flex-column gap-2">

        <router-link to="/admin/dashboard" class="nav-link text-white" title="Dashboard">
          <i class="bi bi-speedometer2 me-2"></i>

          <span v-if="!sidebarCollapsed">
            Dashboard
          </span>
        </router-link>


        <router-link to="/admin/courses" class="nav-link text-white" title="Courses">
          <i class="bi bi-book me-2"></i>

          <span v-if="!sidebarCollapsed">
            Courses
          </span>
        </router-link>


        <router-link to="/admin/examinations" class="nav-link text-white" title="Examinations">
          <i class="bi bi-file-earmark-text me-2"></i>

          <span v-if="!sidebarCollapsed">
            Examinations
          </span>
        </router-link>


        <router-link to="/admin/examiners" class="nav-link text-white" title="Examiners">
          <i class="bi bi-person-badge me-2"></i>

          <span v-if="!sidebarCollapsed">
            Examiners
          </span>
        </router-link>


        <router-link to="/admin/students" class="nav-link text-white" title="Students">
          <i class="bi bi-people me-2"></i>

          <span v-if="!sidebarCollapsed">
            Students
          </span>
        </router-link>


        <router-link to="/admin/reports" class="nav-link text-white" title="Reports">
          <i class="bi bi-bar-chart me-2"></i>

          <span v-if="!sidebarCollapsed">
            Reports
          </span>
        </router-link>


        <router-link to="/admin/slots" class="nav-link text-white" title="All Slots">
          <i class="bi bi-calendar3 me-2"></i>

          <span v-if="!sidebarCollapsed">
            All Slots
          </span>
        </router-link>


        <router-link to="/admin/bookings" class="nav-link text-white" title="All Bookings">
          <i class="bi bi-bookmark-check me-2"></i>

          <span v-if="!sidebarCollapsed">
            All Bookings
          </span>
        </router-link>


        <router-link to="/admin/history" class="nav-link text-white" title="History">
          <i class="bi bi-clock-history me-2"></i>

          <span v-if="!sidebarCollapsed">
            History
          </span>
        </router-link>

        <span @click="logout"
          class="nav-link text-white d-flex align-items-center gap-2 px-3 py-2 rounded-3 sidebar-logout-link">
          <i class="bi bi-box-arrow-right"></i> Logout
      </span>


      </nav>


    </aside>


    <!-- MAIN CONTENT -->
    <main class="flex-grow-1">

      <!-- HEADER -->
      <header class="bg-white p-3 border-bottom d-flex justify-content-between align-items-center">

        <h5 class="fw-bold mb-0">
          Admin Dashboard
        </h5>

        <span class="text-secondary">
          <i class="bi bi-shield-lock me-1"></i>
          Administrator
        </span>

      </header>


      <!-- PAGE -->
      <section class="p-4">

        <router-view />

      </section>

    </main>

  </div>

</template>


<style scoped>
.sidebar {
  width: 240px;
  min-width: 240px;
  transition: all 0.25s ease;
}

.sidebar.collapsed {
  width: 70px;
  min-width: 70px;
}


/* Navigation links */

.nav-link {
  border-radius: 8px;
  padding: 10px 12px;
  transition: all 0.2s ease;
}


/* Hover */

.nav-link:hover {
  background-color: rgba(255, 255, 255, 0.15);
}


/* ACTIVE ROUTE */

.nav-link.router-link-active {
  background-color: rgba(255, 255, 255, 0.25);
  font-weight: 600;
}


/* Toggle button */

.toggle-btn {
  border: none;
  font-size: 20px;
  padding: 8px;
}

.toggle-btn:hover {
  background-color: rgba(255, 255, 255, 0.15);
}
</style>