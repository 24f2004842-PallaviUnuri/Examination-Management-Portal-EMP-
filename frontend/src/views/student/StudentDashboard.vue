<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_role')
    localStorage.removeItem('user_id')

    router.push('/login')
}
</script>

<template>
    <div class="min-vh-100 bg-light">

        
        <nav class="navbar navbar-dark bg-primary px-4">
            <span class="navbar-brand fw-bold">
                EMP - Student Portal
            </span>

            <div class="d-flex align-items-center gap-3">
                <span class="text-white">Student</span>

                <button class="btn btn-outline-light btn-sm" @click="logout">
                    Logout
                </button>
            </div>
        </nav>

        <div class="container-fluid">
            <div class="row">

                
                <div class="col-md-2 bg-white border-end min-vh-100 p-3">

                    <h6 class="text-muted mb-3">STUDENT MENU</h6>

                    <div class="nav flex-column gap-2">

                        <router-link to="/student/dashboard" class="nav-link" active-class="active">
                            Dashboard
                        </router-link>

                        <router-link to="/student/examinations" class="nav-link">
                            Available Examinations
                        </router-link>

                        <router-link to="/student/bookings" class="nav-link">
                            My Bookings
                        </router-link>

                        <router-link to="/student/history" class="nav-link">
                            Examination History
                        </router-link>

                        <router-link to="/student/profile" class="nav-link">
                            My Profile
                        </router-link>

                    </div>
                </div>

                
                <div class="col-md-10 p-4">
                    <router-view />
                </div>

            </div>
        </div>

    </div>
</template>
