<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const examiner = ref([])

const formData = ref({
  username: '',
  name: '',
  email: '',
  password: '',
  department: '',
  contact_details: '',
  account_status: 'active'
})

const isEditing = ref(false)
const editingExaminerId = ref(null)

const errorMessage = ref('')

async function fetchExaminers() {
  try {
    const response = await api.get('/admin/examiners')
    examiner.value = response.data.examiner || []
    errorMessage.value = ''
  } catch (error) {
    console.error('Error fetching examiners:', error)
    errorMessage.value =
      error.response?.data?.error || 'Unable to fetch examiners'
  }
}

function resetForm() {
  formData.value = {
    username: '',
    name: '',
    email: '',
    password: '',
    department: '',
    contact_details: '',
    account_status: 'active'
  }

  isEditing.value = false
  editingExaminerId.value = null
}

async function createExaminer() {
  try {
    await api.post('/admin/examiners', formData.value)

    alert('Examiner created successfully!')

    resetForm()
    await fetchExaminers()

  } catch (error) {
    console.error('Error creating examiner:', error)

    errorMessage.value =
      error.response?.data?.error || 'Unable to create examiner'
  }
}

function editExaminer(item) {
  formData.value = {
    username: item.username,
    name: item.name,
    email: item.email_id,
    password: '',
    department: item.department || '',
    contact_details: item.contact_details || '',
    account_status: item.account_status || 'active'
  }

  editingExaminerId.value = item.id
  isEditing.value = true

  errorMessage.value = ''
}

async function updateExaminer() {
  try {
    await api.put(
      `/admin/examiners/${editingExaminerId.value}`,
      formData.value
    )

    alert('Examiner updated successfully!')

    resetForm()
    await fetchExaminers()

  } catch (error) {
    console.error('Error updating examiner:', error)

    errorMessage.value =
      error.response?.data?.message || 'Unable to update examiner'
  }
}

function handleSubmit() {
  if (isEditing.value) {
    updateExaminer()
  } else {
    createExaminer()
  }
}

async function toggleExaminerStatus(item) {
  try {
    const nextStatus = item.account_status === 'active' ? 'deactivated' : 'active'
    const action = nextStatus === 'active' ? 'activate' : 'deactivate'
    await api.put(`/admin/examiners/${item.id}/${action}`)
    await fetchExaminers()

  } catch (error) {
    console.error(error)
    errorMessage.value = error.response?.data?.message || 'Unable to update examiner status'
  }
}

onMounted(() => {
  fetchExaminers()
})
</script>

<template>
  <div class="container-fluid py-3">

    
    <div class="mb-4">
      <h3 class="fw-bold">Examiner Management</h3>
      <p class="text-muted">
        Register and manage examiners.
      </p>
    </div>

    
    <div v-if="errorMessage" class="alert alert-danger">
      {{ errorMessage }}
    </div>

    
    <div class="card shadow-sm mb-4">
      <div class="card-body p-4">

        <h5 class="fw-bold mb-4">
          {{ isEditing ? 'Edit Examiner' : 'Add New Examiner' }}
        </h5>

        <form @submit.prevent="handleSubmit">

          
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Username</label>
              <input type="text" class="form-control" v-model="formData.username" placeholder="Enter username" required>
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label">Examiner Name</label>
              <input type="text" class="form-control" v-model="formData.name" placeholder="Enter examiner name"
                required>
            </div>
          </div>

          
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Email ID</label>
              <input type="email" class="form-control" v-model="formData.email" placeholder="Enter email" required>
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label">Department</label>
              <input type="text" class="form-control" v-model="formData.department" placeholder="Enter department"
                required>
            </div>
          </div>

          
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Contact Information</label>
              <input type="text" class="form-control" v-model="formData.contact_details"
                placeholder="Enter contact information">
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label">
                {{ isEditing ? 'New Password (Optional)' : 'Password' }}
              </label>

              <input type="password" class="form-control" v-model="formData.password" :required="!isEditing"
                placeholder="Enter password">
            </div>
          </div>

          
          <div class="row" v-if="isEditing">

            <div class="col-md-6 mb-3">
              <label class="form-label">Account Status</label>
              <select class="form-select" v-model="formData.account_status">
                <option value="active">Active</option>
                <option value="suspended">Suspended</option>
                <option value="deactivated">Deactivated</option>
              </select>
            </div>

          </div>

          
          
          <div class="mt-3">
            <button type="submit" class="btn btn-primary">
              {{ isEditing ? 'Update Examiner' : 'Add Examiner' }}
            </button>

            <button v-if="isEditing" type="button" class="btn btn-secondary ms-2" @click="resetForm">
              Cancel
            </button>
          </div>

        </form>
      </div>
    </div>

    
    <div class="card shadow-sm">

      <div class="card-header bg-white">
        <h5 class="mb-0">Examiner List</h5>
      </div>

      <div class="card-body">

        <div class="table-responsive">
          <table class="table table-hover">

            <thead class="table-light">
              <tr>
                <th>ID</th>
                <th>Examiner Name</th>
                <th>Email</th>
                <th>Department</th>
                <th>Contact</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>

              <tr v-for="item in examiner" :key="item.id">

                <td>{{ item.id }}</td>
                <td>{{ item.name }}</td>
                <td>{{ item.email_id }}</td>
                <td>{{ item.department || '-' }}</td>
                <td>{{ item.contact_details || '-' }}</td>
                <td>
                  <span class="badge" :class="item.account_status === 'active' ? 'bg-success' : 'bg-secondary'">
                    {{ item.account_status }}
                  </span>
                </td>

                <td>
                  <button class="btn btn-sm btn-outline-primary me-2" @click="editExaminer(item)">
                    Edit
                  </button>

                  <button class="btn btn-sm" :class="item.account_status === 'active' ? 'btn-outline-danger' : 'btn-outline-success'"
                    @click="toggleExaminerStatus(item)">
                    {{ item.account_status === 'active' ? 'Deactivate' : 'Activate' }}
                  </button>
                </td>

              </tr>

              <tr v-if="examiner.length === 0">
                <td colspan="7" class="text-center text-muted">
                  No examiners found.
                </td>
              </tr>

            </tbody>

          </table>
        </div>

      </div>
    </div>

  </div>

</template>
