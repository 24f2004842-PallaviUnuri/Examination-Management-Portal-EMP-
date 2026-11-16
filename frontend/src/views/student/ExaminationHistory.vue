
<template>
  <div class="container-fluid py-4">

    
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3 class="mb-1">Examination History</h3>
        <p class="text-muted mb-0">
          View your examination bookings and results.
        </p>
      </div>

      <button
        v-if="!downloadUrl"
        class="btn btn-primary"
        @click="exportResults"
        :disabled="exporting"
      >
        <span
          v-if="exporting"
          class="spinner-border spinner-border-sm me-2"
        ></span>
        {{ exporting ? 'Generating...' : 'Export Results' }}
      </button>

      <button
        v-else
        class="btn btn-success"
        @click="downloadCSV"
      >
        Download CSV
      </button>
    </div>

    
    <div
      v-if="exportMessage"
      class="alert"
      :class="exportError ? 'alert-danger' : 'alert-info'"
    >
      {{ exportMessage }}
    </div>

    
    <div class="row g-3 mb-4">

      <div class="col-md-4">
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <p class="text-muted mb-1">Total Examinations</p>
            <h3>{{ bookings.length }}</h3>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <p class="text-muted mb-1">Completed Evaluations</p>
            <h3>{{ results.length }}</h3>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <p class="text-muted mb-1">Upcoming Examinations</p>
            <h3>{{ upcomingCount }}</h3>
          </div>
        </div>
      </div>

    </div>

    
    <div class="card shadow-sm border-0 mb-3">
      <div class="card-body">
        <div class="row g-3">

          <div class="col-md-8">
            <input
              v-model="search"
              type="text"
              class="form-control"
              placeholder="Search examination or course..."
            />
          </div>

          <div class="col-md-4">
            <select
              v-model="selectedStatus"
              class="form-select"
            >
              <option value="all">All Statuses</option>
              <option value="completed">Completed</option>
              <option value="booked">Booked</option>
              <option value="cancelled">Cancelled</option>
              <option value="pending">Awaiting Evaluation</option>
            </select>
          </div>

        </div>
      </div>
    </div>

    
    <div class="card shadow-sm border-0">

      <div class="card-header bg-white py-3">
        <h5 class="mb-0">All Examinations</h5>
      </div>

      <div class="card-body p-0">

        <div v-if="loading" class="text-center py-5">
          <div class="spinner-border text-primary"></div>
          <p class="text-muted mt-2">Loading examinations...</p>
        </div>

        <div v-else-if="error" class="alert alert-danger m-3">
          {{ error }}
          <button
            class="btn btn-sm btn-outline-danger ms-2"
            @click="fetchData"
          >
            Retry
          </button>
        </div>

        <div
          v-else-if="filteredBookings.length === 0"
          class="text-center py-5 text-muted"
        >
          No examinations found.
        </div>

        <div v-else class="table-responsive">

          <table class="table table-hover align-middle mb-0">

            <thead class="table-light">
              <tr>
                <th>Examination</th>
                <th>Course</th>
                <th>Date</th>
                <th>Examiner</th>
                <th>Status</th>
                <th>Marks</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="booking in filteredBookings"
                :key="booking.booking_id"
              >

                <td>
                  <div class="fw-semibold">
                    {{ booking.examination.name }}
                  </div>
                  <small class="text-muted">
                    {{ booking.examination.exam_type }}
                  </small>
                </td>

                <td>{{ booking.course_name || '—' }}</td>

                <td>
                  {{ formatDate(booking.slot.date) }}
                  <div class="small text-muted">
                    {{ booking.slot.start_time }}
                    -
                    {{ booking.slot.end_time }}
                  </div>
                </td>

                <td>{{ booking.examiner || '—' }}</td>

                <td>
                  <span
                    class="badge"
                    :class="statusClass(booking)"
                  >
                    {{ statusLabel(booking) }}
                  </span>
                </td>

                <td>
                  <span v-if="getResult(booking)">
                    {{ getResult(booking).total_marks }}
                  </span>
                  <span v-else>—</span>
                </td>

                <td>
                  <button
                    v-if="getResult(booking)"
                    class="btn btn-sm btn-outline-primary"
                    @click="viewResult(booking)"
                  >
                    View Result
                  </button>

                  <span
                    v-else
                    class="text-muted small"
                  >
                    —
                  </span>
                </td>

              </tr>
            </tbody>

          </table>
        </div>

      </div>
    </div>

    
    <div
      v-if="selectedResult"
      class="card shadow-sm border-0 mt-4"
    >
      <div class="card-header bg-white d-flex justify-content-between">
        <h5 class="mb-0">Result Details</h5>
        <button
          class="btn-close"
          @click="selectedResult = null"
        ></button>
      </div>

      <div class="card-body">
        <h6>{{ selectedResult.examination.name }}</h6>

        <p class="mb-1">
          <strong>Course:</strong>
          {{ selectedResult.examination.course }}
        </p>

        <p class="mb-1">
          <strong>Exam Type:</strong>
          {{ selectedResult.examination.exam_type }}
        </p>

        <p class="mb-1">
          <strong>Total Marks:</strong>
          {{ selectedResult.total_marks }}
        </p>

        <div v-if="selectedResult.criterion_scores?.length" class="my-3">
          <strong>Criterion scores:</strong>
          <ul class="mb-0 mt-1">
            <li v-for="score in selectedResult.criterion_scores" :key="score.criterion">
              {{ score.criterion }}: {{ score.marks }} / {{ score.max_marks }}
            </li>
          </ul>
        </div>

        <p class="mb-1">
          <strong>Remarks:</strong>
          {{ selectedResult.remarks || 'No remarks provided.' }}
        </p>

        <p class="mb-0">
          <strong>Evaluation Date:</strong>
          {{ formatDate(selectedResult.evaluation_date) }}
        </p>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import api from '@/services/api';

const bookings = ref([]);
const results = ref([]);
const upcoming = ref([]);

const loading = ref(false);
const error = ref('');

const search = ref('');
const selectedStatus = ref('all');

const selectedResult = ref(null);

const exporting = ref(false);
const exportMessage = ref('');
const exportError = ref(false);
const downloadUrl = ref('');
const downloadFilename = ref('');

let pollingTimer = null;
let pollingCount = 0;

const fetchData = async () => {
  loading.value = true;
  error.value = '';

  try {
    const [bookingResponse, resultResponse, upcomingResponse] =
      await Promise.all([
        api.get('/student/bookings'),
        api.get('/student/results'),
        api.get('/student/upcoming')
      ]);

    bookings.value = bookingResponse.data.bookings || [];
    results.value = resultResponse.data.results || [];
    upcoming.value =
      upcomingResponse.data.upcoming_examinations || [];

  } catch (err) {
    console.error('Failed to fetch examination history:', err);

    error.value =
      err.response?.data?.error ||
      'Unable to load examination history.';

  } finally {
    loading.value = false;
  }
};

const upcomingCount = computed(() => upcoming.value.length);

const getResult = (booking) => {
  return results.value.find(result =>
    result.examination.id === booking.examination.id &&
    result.date === booking.slot.date
  );
};

const todayIST = () => new Intl.DateTimeFormat('en-CA', {
  timeZone: 'Asia/Kolkata',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit'
}).format(new Date());

const filteredBookings = computed(() => {
  return bookings.value.filter(booking => {

    const keyword = search.value.toLowerCase();

    const matchesSearch =
      booking.examination.name.toLowerCase().includes(keyword) ||
      (booking.course || '').toLowerCase().includes(keyword);

    const result = getResult(booking);

    let matchesStatus = true;

    if (selectedStatus.value === 'completed') {
      matchesStatus = !!result;

    } else if (selectedStatus.value === 'pending') {
      matchesStatus =
        booking.status === 'booked' &&
        !result &&
        booking.slot.date < todayIST();

    } else {
      matchesStatus =
        selectedStatus.value === 'all' ||
        booking.status === selectedStatus.value;
    }

    return matchesSearch && matchesStatus;
  });
});

const statusLabel = (booking) => {
  if (getResult(booking)) return 'Completed';

  if (
    booking.status === 'booked' &&
    booking.slot.date < todayIST()
  ) {
    return 'Awaiting Evaluation';
  }

  return booking.status;
};

const statusClass = (booking) => {
  if (getResult(booking)) return 'bg-success';

  if (booking.status === 'cancelled') return 'bg-danger';

  if (booking.status === 'booked') {
    return booking.slot.date < todayIST()
      ? 'bg-warning text-dark'
      : 'bg-primary';
  }

  return 'bg-secondary';
};

const formatDate = (date) => {
  if (!date) return '—';

  return new Date(`${date.slice(0, 10)}T00:00:00+05:30`)
    .toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      timeZone: 'Asia/Kolkata'
    });
};

const viewResult = (booking) => {
  selectedResult.value = getResult(booking);
};

const exportResults = async () => {
  exporting.value = true;
  exportError.value = false;
  exportMessage.value = 'Requesting CSV export...';
  downloadUrl.value = '';
  pollingCount = 0;

  try {
    const response = await api.post('/jobs/export/results');

    const taskId = response.data.task_id;

    if (!taskId) {
      throw new Error('The server did not return a task ID.');
    }

    exportMessage.value = 'Your CSV is being generated...';

    checkExportStatus(taskId);

  } catch (err) {
    exporting.value = false;
    exportError.value = true;
    exportMessage.value =
      err.response?.data?.error ||
      err.message ||
      'Unable to start CSV export.';
  }
};

const checkExportStatus = async (taskId) => {
  try {
    const response = await api.get(`/jobs/status/${taskId}`);
    const data = response.data;

    if (data.state === 'SUCCESS') {
      const taskResult = data.result;

      if (!taskResult || taskResult.status !== 'success') {
        throw new Error(
          taskResult?.error || 'CSV generation failed.'
        );
      }

      if (!taskResult.filename) {
        throw new Error('CSV filename was not returned.');
      }

      downloadFilename.value = taskResult.filename;
      downloadUrl.value = 'ready';

      exporting.value = false;
      exportMessage.value =
        `CSV ready! ${taskResult.rows} records exported.`;

      return;
    }

    if (data.state === 'FAILURE') {
      throw new Error('CSV export task failed.');
    }

    pollingCount++;

    if (pollingCount >= 60) {
      throw new Error('Export is taking too long. Please try again.');
    }

    pollingTimer = setTimeout(() => {
      checkExportStatus(taskId);
    }, 2000);

  } catch (err) {
    exporting.value = false;
    exportError.value = true;
    exportMessage.value =
      err.response?.data?.error ||
      err.message ||
      'Unable to check export status.';
  }
};

const downloadCSV = async () => {
  try {
    const response = await api.get(
      `/jobs/download/${encodeURIComponent(downloadFilename.value)}`,
      { responseType: 'blob' }
    );

    const blobUrl = window.URL.createObjectURL(response.data);
    const link = document.createElement('a');

    link.href = blobUrl;
    link.download = downloadFilename.value;

    document.body.appendChild(link);
    link.click();
    link.remove();

    window.URL.revokeObjectURL(blobUrl);

  } catch (err) {
    exportError.value = true;
    exportMessage.value = 'Unable to download CSV. Please try again.';
  }
};

onMounted(fetchData);

onUnmounted(() => {
  if (pollingTimer) {
    clearTimeout(pollingTimer);
  }
});
</script>
