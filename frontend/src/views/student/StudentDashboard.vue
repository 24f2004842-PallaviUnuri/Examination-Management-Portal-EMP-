<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const router = useRouter()
const route = useRoute()
const sidebarCollapsed = ref(false)

const pageTitle = computed(() => {
    if (/^\/student\/examinations\/[^/]+\/slots/.test(route.path)) return 'Examination Slots'

    const pageTitles = {
        '/student/dashboard': 'Student Dashboard',
        '/student/examinations': 'Available Examinations',
        '/student/bookings': 'My Bookings',
        '/student/history': 'Examination History',
        '/student/profile': 'My Profile'
    }

    return pageTitles[route.path] || 'Student Portal'
})

function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
}

function logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_role')
    localStorage.removeItem('user_id')

    router.push('/login')
}
</script>

<template>
    <div class="d-flex min-vh-100 bg-light">
        <aside class="bg-primary text-white p-3 d-flex flex-column sidebar" :class="{ collapsed: sidebarCollapsed }">
            <div class="d-flex align-items-center justify-content-between mb-4">
                <h4 v-if="!sidebarCollapsed" class="fw-bold p-2 mb-0"><i class="bi bi-mortarboard me-2"></i>EMP Student</h4>
                <button class="btn btn-primary toggle-btn" @click="toggleSidebar" title="Toggle sidebar" aria-label="Toggle sidebar">
                    <i class="bi" :class="sidebarCollapsed ? 'bi-layout-sidebar-inset' : 'bi-layout-sidebar'"></i>
                </button>
            </div>

            <nav class="nav flex-column gap-2">
                <router-link to="/student/dashboard" class="nav-link text-white" title="Dashboard" exact-active-class="router-link-active">
                    <i class="bi bi-speedometer2 me-2"></i><span v-if="!sidebarCollapsed">Dashboard</span>
                </router-link>
                <router-link to="/student/examinations" class="nav-link text-white" title="Available Examinations">
                    <i class="bi bi-file-earmark-text me-2"></i><span v-if="!sidebarCollapsed">Available Examinations</span>
                </router-link>
                <router-link to="/student/bookings" class="nav-link text-white" title="My Bookings">
                    <i class="bi bi-bookmark-check me-2"></i><span v-if="!sidebarCollapsed">My Bookings</span>
                </router-link>
                <router-link to="/student/history" class="nav-link text-white" title="Examination History">
                    <i class="bi bi-clock-history me-2"></i><span v-if="!sidebarCollapsed">Examination History</span>
                </router-link>
                <router-link to="/student/profile" class="nav-link text-white" title="My Profile">
                    <i class="bi bi-person-circle me-2"></i><span v-if="!sidebarCollapsed">My Profile</span>
                </router-link>
                <button @click="logout" class="nav-link text-white text-start border-0 bg-transparent sidebar-logout-link" title="Logout">
                    <i class="bi bi-box-arrow-right me-2"></i><span v-if="!sidebarCollapsed">Logout</span>
                </button>
            </nav>
        </aside>

        <main class="flex-grow-1 min-w-0">
            <header class="bg-white p-3 border-bottom d-flex justify-content-between align-items-center">
                <h5 class="fw-bold mb-0"><i class="bi bi-mortarboard me-2 text-primary"></i>{{ pageTitle }}</h5>
                <span class="text-secondary"><i class="bi bi-person-badge me-1"></i>Student</span>
            </header>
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

.nav-link {
    border-radius: 8px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

.nav-link:hover {
    background-color: rgba(255, 255, 255, 0.15) !important;
}

.nav-link.router-link-active {
    background-color: rgba(255, 255, 255, 0.25);
    font-weight: 600;
}

.toggle-btn {
    border: none;
    font-size: 20px;
    padding: 8px;
}

.toggle-btn:hover {
    background-color: rgba(255, 255, 255, 0.15);
}

.sidebar-logout-link {
    font: inherit;
    cursor: pointer;
}

.min-w-0 {
    min-width: 0;
}
</style>
