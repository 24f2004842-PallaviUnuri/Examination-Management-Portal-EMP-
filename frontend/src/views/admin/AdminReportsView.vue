
<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import api from '@/services/api'

const examinations = ref([])
const errorMessage = ref('')
const message = ref('')

const isExporting = ref(false)
const isGeneratingReport = ref(false)
const reportTaskStatus = ref('')
const currentExamId = ref(null)
const taskStatus = ref('')
const pollingInterval = ref(null)

async function fetchExaminations() {
    try {
        const response = await api.get('/admin/examinations')
        examinations.value = response.data.examinations || []
    } catch (error) {
        console.error(error)
        errorMessage.value = 'Unable to fetch examinations.'
    }
}

async function exportExam(exam) {
    if (isExporting.value) return

    try {
        isExporting.value = true
        currentExamId.value = exam.id
        taskStatus.value = 'Starting export...'
        message.value = ''
        errorMessage.value = ''

        const response = await api.post(`/jobs/export/exam/${exam.id}`)
        const taskId = response.data.task_id

        taskStatus.value = 'Export started. Waiting for completion...'

        pollingInterval.value = setInterval(() => {
            checkTaskStatus(taskId)
        }, 2000)

    } catch (error) {
        console.error(error)
        errorMessage.value = error.response?.data?.error || 'Unable to start export.'
        isExporting.value = false
        currentExamId.value = null
    }
}

function stopPolling() {
    if (pollingInterval.value) {
        clearInterval(pollingInterval.value)
        pollingInterval.value = null
    }
}

async function triggerMonthlyReport() {
    if (isGeneratingReport.value) return

    try {
        isGeneratingReport.value = true
        reportTaskStatus.value = 'Generating report...'
        message.value = ''
        errorMessage.value = ''

        const response = await api.post('/jobs/reports/monthly')
        const taskId = response.data.task_id

        reportTaskStatus.value = 'Report generation started...'

        const poll = setInterval(async () => {
            try {
                const res = await api.get(`/jobs/status/${taskId}`)
                if (res.data.state === 'SUCCESS') {
                    clearInterval(poll)
                    isGeneratingReport.value = false
                    const result = res.data.result
                    if (result && result.filename) {
                        await downloadCSV(result.filename)
                        message.value = 'Monthly report generated and downloaded!'
                    } else {
                        message.value = result?.message || 'Monthly report generated successfully!'
                    }
                } else if (res.data.state === 'FAILURE') {
                    clearInterval(poll)
                    isGeneratingReport.value = false
                    errorMessage.value = 'Report generation failed.'
                }
            } catch {
                clearInterval(poll)
                isGeneratingReport.value = false
            }
        }, 2000)

    } catch (err) {
        isGeneratingReport.value = false
        errorMessage.value = err.response?.data?.error || 'Unable to generate report.'
    }
}

async function checkTaskStatus(taskId) {
    try {
        const response = await api.get(`/jobs/status/${taskId}`)
        const taskState = response.data.state

        if (taskState === 'PENDING' || taskState === 'STARTED') {
            taskStatus.value = response.data.status
            return
        }

        if (taskState === 'SUCCESS') {
            const result = response.data.result

            if (result.status !== 'success') {
                errorMessage.value = result.error || 'CSV export failed.'
                stopPolling()
                return
            }

            taskStatus.value = 'Export completed. Downloading CSV...'
            await downloadCSV(result.filename)
            stopPolling()
            message.value = `CSV exported successfully. ${result.rows} rows exported.`
            isExporting.value = false
            currentExamId.value = null
            return
        }

        if (taskState === 'FAILURE') {
            errorMessage.value = response.data.error || 'CSV export failed.'
            stopPolling()
            isExporting.value = false
            currentExamId.value = null
            return
        }

        if (taskState === 'RETRY') {
            taskStatus.value = response.data.status
            return
        }

        console.error('Unexpected task state:', response.data)

    } catch (error) {
        console.error('Error checking task status:', error)
        stopPolling()
        errorMessage.value = 'Unable to check export status.'
    }
}

async function downloadCSV(filename) {
    const response = await api.get(
        `/jobs/download/${encodeURIComponent(filename)}`,
        { responseType: 'blob' }
    )

    const fileURL = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = fileURL
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(fileURL)
}

onUnmounted(() => {
    if (pollingInterval.value) {
        clearInterval(pollingInterval.value)
    }
})

onMounted(() => {
    fetchExaminations()
})
</script>

<template>
    <div class="container-fluid py-3">

        <div class="mb-4">
            <h3 class="fw-bold">Reports</h3>
            <p class="text-muted">
                Generate and download examination reports.
            </p>
        </div>

        
        <div v-if="message" class="alert alert-success alert-dismissible">
            {{ message }}
            <button type="button" class="btn-close" @click="message = ''"></button>
        </div>

        
        <div v-if="errorMessage" class="alert alert-danger">
            {{ errorMessage }}
        </div>

        
        <div v-if="isExporting" class="alert alert-info">
            <strong>Export in progress</strong>
            <div>{{ taskStatus }}</div>
            <div class="spinner-border spinner-border-sm mt-2"></div>
        </div>

        
        <div class="card shadow-sm mb-4">
            <div class="card-header bg-white py-3 d-flex justify-content-between align-items-center">
                <div>
                    <h5 class="mb-0">Monthly Admin Report</h5>
                    <p class="text-muted small mb-0">
                        Includes exams conducted, participants, and examiners involved.
                    </p>
                </div>
                <button
                    class="btn btn-sm btn-outline-success"
                    :disabled="isGeneratingReport"
                    @click="triggerMonthlyReport"
                >
                    <span v-if="isGeneratingReport">
                        <span class="spinner-border spinner-border-sm me-1"></span>
                        {{ reportTaskStatus || 'Generating...' }}
                    </span>
                    <span v-else>
                        <i class="bi bi-file-earmark-bar-graph me-1"></i>
                        Generate Monthly Report
                    </span>
                </button>
            </div>
        </div>

        
        <div class="card shadow-sm">

            <div class="card-header bg-white py-3">
                <h5 class="mb-0">Examination CSV Export</h5>
            </div>

            <div class="card-body">

                <div class="table-responsive">

                    <table class="table table-hover align-middle">

                        <thead class="table-light">
                            <tr>
                                <th>ID</th>
                                <th>Examination</th>
                                <th>Course</th>
                                <th>Type</th>
                                <th>Status</th>
                                <th>Action</th>
                            </tr>
                        </thead>

                        <tbody>

                            <tr
                                v-for="exam in examinations"
                                :key="exam.id"
                            >

                                <td>{{ exam.id }}</td>

                                <td>{{ exam.name }}</td>

                                <td>
                                    {{ exam.course_name || exam.course?.name || '-' }}
                                </td>

                                <td>{{ exam.exam_type }}</td>

                                <td>
                                    <span class="badge bg-secondary">
                                        {{ exam.status }}
                                    </span>
                                </td>

                                <td>
                                    <button
                                        class="btn btn-sm btn-outline-primary"
                                        :disabled="isExporting"
                                        @click="exportExam(exam)"
                                    >
                                        <span
                                            v-if="isExporting && currentExamId === exam.id"
                                        >
                                            Exporting...
                                        </span>

                                        <span v-else>
                                            <i class="bi bi-download"></i>
                                            Export CSV
                                        </span>
                                    </button>
                                </td>

                            </tr>

                            <tr v-if="examinations.length === 0">
                                <td colspan="6" class="text-center text-muted py-4">
                                    No examinations found.
                                </td>
                            </tr>

                        </tbody>

                    </table>

                </div>

            </div>

        </div>

    </div>
</template>
