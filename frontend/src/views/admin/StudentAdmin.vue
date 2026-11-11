<template>
    <div class="container-fluid py-4">

        <!-- Page Header -->
        <div class="d-flex justify-content-between align-items-center mb-4">
            <div>
                <h2 class="fw-bold mb-1">Students</h2>
                <p class="text-muted mb-0">
                    View and manage registered students.
                </p>
            </div>
        </div>

        <!-- Search and Filter -->
        <div class="card shadow-sm mb-4">
            <div class="card-body">

                <div class="row">

                    <!-- Search -->
                    <div class="col-md-8 mb-3 mb-md-0">
                        <label class="form-label fw-semibold">
                            Search Student
                        </label>

                        <input type="text" class="form-control" placeholder="Search by username or email"
                            v-model="searchText" />
                    </div>

                    <!-- Status Filter -->
                    <div class="col-md-4">
                        <label class="form-label fw-semibold">
                            Account Status
                        </label>

                        <select class="form-select" v-model="statusFilter">
                            <option value="all">All</option>
                            <option value="active">Active</option>
                            <option value="suspended">Suspended</option>
                            <option value="deactivated">Deactivated</option>
                        </select>
                    </div>

                </div>

            </div>
        </div>

        <!-- Students Table -->
        <div class="card shadow-sm">

            <div class="card-body">

                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h5 class="fw-semibold mb-0">
                        Registered Students
                    </h5>

                    <span class="text-muted small">
                        {{ filteredStudents.length }} student(s)
                    </span>
                </div>

                <!-- Loading -->
                <div v-if="loading" class="text-center py-4">
                    <div class="spinner-border"></div>
                    <p class="text-muted mt-2 mb-0">
                        Loading students...
                    </p>
                </div>

                <!-- Error -->
                <div v-else-if="error" class="alert alert-danger">
                    {{ error }}
                </div>

                <!-- Empty -->
                <div v-else-if="filteredStudents.length === 0" class="text-center py-5">
                    <p class="text-muted mb-0">
                        No students found.
                    </p>
                </div>

                <!-- Table -->
                <div v-else class="table-responsive">

                    <table class="table table-hover align-middle">

                        <thead class="table-light">
                            <tr>
                                <th>ID</th>
                                <th>Username</th>
                                <th>Email</th>
                                <th>Status</th>
                                <th>Registered On</th>
                                <th class="text-end">Action</th>
                            </tr>
                        </thead>

                        <tbody>

                            <tr v-for="student in filteredStudents" :key="student.id">

                                <td>
                                    {{ student.id }}
                                </td>

                                <td class="fw-semibold">
                                    {{ student.username }}
                                </td>

                                <td>
                                    {{ student.email }}
                                </td>

                                <td>
                                    <span class="badge" :class="statusBadgeClass(student.account_status)">
                                        {{ student.account_status }}
                                    </span>
                                </td>

                                <td>
                                    {{ formatDate(student.created_at) }}
                                </td>

                                <td class="text-end">

                                    <button class="btn btn-sm btn-outline-primary" @click="viewStudent(student)">
                                        View
                                    </button>

                                </td>

                            </tr>

                        </tbody>

                    </table>

                </div>

            </div>
        </div>


        <!-- Student Details -->
        <div v-if="selectedStudent" class="card shadow-sm mt-4">

            <div class="card-body">

                <div class="d-flex justify-content-between align-items-center mb-4">

                    <h5 class="fw-semibold mb-0">
                        Student Details
                    </h5>

                    <button class="btn btn-sm btn-outline-secondary" @click="selectedStudent = null">
                        Close
                    </button>

                </div>


                <div class="row">

                    <div class="col-md-6 mb-3">
                        <label class="text-muted small">
                            Student ID
                        </label>

                        <p class="fw-semibold">
                            {{ selectedStudent.id }}
                        </p>
                    </div>


                    <div class="col-md-6 mb-3">
                        <label class="text-muted small">
                            Username
                        </label>

                        <p class="fw-semibold">
                            {{ selectedStudent.username }}
                        </p>
                    </div>


                    <div class="col-md-6 mb-3">
                        <label class="text-muted small">
                            Email
                        </label>

                        <p class="fw-semibold">
                            {{ selectedStudent.email }}
                        </p>
                    </div>


                    <div class="col-md-6 mb-3">
                        <label class="text-muted small">
                            Account Status
                        </label>

                        <p>
                            <span class="badge" :class="statusBadgeClass(selectedStudent.account_status)">
                                {{ selectedStudent.account_status }}
                            </span>
                        </p>
                    </div>


                    <div class="col-md-6 mb-3">
                        <label class="text-muted small">
                            Registered On
                        </label>

                        <p>
                            {{ formatDate(selectedStudent.created_at) }}
                        </p>
                    </div>


                    <div class="col-md-6 mb-3">
                        <label class="text-muted small">
                            Last Updated
                        </label>

                        <p>
                            {{ formatDate(selectedStudent.updated_at) }}
                        </p>
                    </div>

                </div>


                <!-- Status Actions -->
                <hr />

                <h6 class="fw-semibold mb-3">
                    Account Status
                </h6>

                <div class="d-flex gap-2 flex-wrap">

                    <!-- Activate -->
                    <button v-if="selectedStudent.account_status !== 'active'" class="btn btn-success"
                        @click="updateStatus('active')">
                        Activate
                    </button>


                    <!-- Suspend -->
                    <button v-if="selectedStudent.account_status !== 'suspended'" class="btn btn-warning"
                        @click="updateStatus('suspended')">
                        Suspend
                    </button>


                    <!-- Deactivate -->
                    <button v-if="selectedStudent.account_status !== 'deactivated'" class="btn btn-danger"
                        @click="updateStatus('deactivated')">
                        Deactivate
                    </button>

                </div>

            </div>
        </div>

    </div>
</template>


<script>
import api from "@/services/api";

export default {

    name: "AdminStudent",

    data() {
        return {

            students: [],

            searchText: "",

            statusFilter: "all",

            selectedStudent: null,

            loading: false,

            error: null
        };
    },


    computed: {

        filteredStudents() {

            return this.students.filter((student) => {

                const search = this.searchText.toLowerCase();

                const matchesSearch =
                    student.username.toLowerCase().includes(search) ||
                    student.email.toLowerCase().includes(search);

                const matchesStatus =
                    this.statusFilter === "all" ||
                    student.account_status === this.statusFilter;

                return matchesSearch && matchesStatus;
            });

        }

    },


    methods: {

        // ============================================================
        // Get all students
        // ============================================================

        async fetchStudents() {

            this.loading = true;
            this.error = null;

            try {

                const response = await api.get("/admin/students");

                this.students = response.data;

            } catch (error) {

                console.error(error);

                this.error = "Failed to load students.";

            } finally {

                this.loading = false;

            }
        },


        // ============================================================
        // View student
        // ============================================================

        async viewStudent(student) {

            try {

                const response = await api.get(
                    `/admin/students/${student.id}`
                );

                this.selectedStudent = response.data;

            } catch (error) {

                console.error(error);

                alert("Failed to load student details.");

            }
        },


        // ============================================================
        // Update student status
        // ============================================================

        async updateStatus(status) {

            const confirmed = confirm(
                `Are you sure you want to change the student's status to ${status}?`
            );

            if (!confirmed) {
                return;
            }

            try {

                const response = await api.put(
                    `/admin/students/${this.selectedStudent.id}/status`,
                    {
                        account_status: status
                    }
                );

                this.selectedStudent = response.data.student;

                // Update table
                const index = this.students.findIndex(
                    student => student.id === this.selectedStudent.id
                );

                if (index !== -1) {
                    this.students[index].account_status = status;
                }

            } catch (error) {

                console.error(error);

                alert("Failed to update student status.");

            }
        },


        // ============================================================
        // Status badge
        // ============================================================

        statusBadgeClass(status) {

            if (status === "active") {
                return "bg-success";
            }

            if (status === "suspended") {
                return "bg-warning text-dark";
            }

            if (status === "deactivated") {
                return "bg-danger";
            }

            return "bg-secondary";
        },


        // ============================================================
        // Format date
        // ============================================================

        formatDate(date) {

            if (!date) {
                return "-";
            }

            return new Date(date).toLocaleDateString();

        }

    },


    mounted() {

        this.fetchStudents();

    }

};
</script>