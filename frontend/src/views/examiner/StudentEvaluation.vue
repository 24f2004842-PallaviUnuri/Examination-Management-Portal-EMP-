<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()

const bookingId = route.params.booking_id
const evaluationData = ref(null)
const totalMarks = ref('')
const criterionScores = ref({})
const remarks = ref('')
const message = ref('')
const errorMessage = ref('')
const loading = ref(true)
const submitting = ref(false)

async function loadEvaluation() {
  try {
    loading.value = true
    const response = await api.get(`/examiner/bookings/${bookingId}/evaluation`)
    evaluationData.value = response.data

    for (const rubric of response.data.rubrics || []) {
      criterionScores.value[rubric.id] = response.data.evaluation?.criterion_scores
        ?.find(score => score.rubric_id === rubric.id)?.marks ?? ''
    }

    if (response.data.evaluation) {
      totalMarks.value = response.data.evaluation.total_marks ?? ''
      remarks.value = response.data.evaluation.remarks ?? ''
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to load evaluation data.'
  } finally {
    loading.value = false
  }
}

async function submitEvaluation() {
  if (submitting.value) return

  errorMessage.value = ''
  message.value = ''

  const rubrics = evaluationData.value?.rubrics || []
  if (rubrics.length && rubrics.some(rubric => criterionScores.value[rubric.id] === '')) {
    errorMessage.value = 'Enter a mark for every rubric criterion.'
    return
  }
  if (!rubrics.length && (totalMarks.value === '' || totalMarks.value === null)) {
    errorMessage.value = 'Please enter total marks.'
    return
  }

  try {
    submitting.value = true

    const payload = {
      remarks: remarks.value,
    }
    if (rubrics.length) {
      payload.criterion_scores = rubrics.map(rubric => ({
        rubric_id: rubric.id,
        marks: Number(criterionScores.value[rubric.id]),
      }))
      payload.total_marks = rubrics.reduce((sum, rubric) => sum + Number(criterionScores.value[rubric.id]), 0)
    } else {
      payload.total_marks = parseFloat(totalMarks.value)
    }
    await api.post(`/examiner/bookings/${bookingId}/evaluate`, payload)

    message.value = 'Evaluation submitted successfully!'

    setTimeout(() => {
      router.back()
    }, 1500)

  } catch (err) {
    errorMessage.value = err.response?.data?.error || 'Unable to submit evaluation.'
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadEvaluation()
})
</script>

<template>
  <div class="container py-4">

    <div class="mb-4 d-flex align-items-center gap-2">
      <button class="btn btn-outline-secondary btn-sm" @click="router.back()">
        &larr; Back
      </button>
      <h4 class="fw-bold mb-0">Student Evaluation</h4>
    </div>

    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
      <p class="mt-2 text-muted">Loading evaluation form...</p>
    </div>

    <template v-else-if="evaluationData">

      
      <div v-if="message" class="alert alert-success">
        {{ message }}
      </div>

      
      <div v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </div>

      
      <div class="card shadow-sm mb-4">
        <div class="card-header bg-white py-3">
          <h5 class="mb-0">Student Details</h5>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-6">
              <p class="mb-1"><strong>Student:</strong> {{ evaluationData.student_username }}</p>
              <p class="mb-1"><strong>Email:</strong> {{ evaluationData.student_email }}</p>
            </div>
            <div class="col-md-6">
              <p class="mb-1"><strong>Examination:</strong> {{ evaluationData.examination_name }}</p>
              <p class="mb-1"><strong>Max Marks:</strong> {{ evaluationData.max_marks }}</p>
            </div>
          </div>
        </div>
      </div>

      
      <div v-if="evaluationData.rubrics && evaluationData.rubrics.length > 0" class="card shadow-sm mb-4">
        <div class="card-header bg-white py-3">
          <h5 class="mb-0">Evaluation Rubrics</h5>
        </div>
        <div class="card-body p-0">
          <table class="table table-bordered align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Criterion</th>
                <th>Max Marks</th>
                <th>Weightage</th>
                <th>Description</th>
                <th>Your Mark</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rubric in evaluationData.rubrics" :key="rubric.id">
                <td>{{ rubric.criterion_name }}</td>
                <td>{{ rubric.max_marks }}</td>
                <td>{{ rubric.weightage }}</td>
                <td class="text-muted small">{{ rubric.description || '-' }}</td>
                <td><input v-model="criterionScores[rubric.id]" class="form-control form-control-sm" type="number" min="0" :max="rubric.max_marks" step="0.5" required></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      
      <div class="card shadow-sm">
        <div class="card-header bg-white py-3">
          <h5 class="mb-0">
            {{ evaluationData.evaluation && evaluationData.evaluation.status === 'completed'
              ? 'Update Evaluation'
              : 'Submit Evaluation'
            }}
          </h5>
        </div>
        <div class="card-body">

          
          <div
            v-if="evaluationData.evaluation && evaluationData.evaluation.status === 'completed'"
            class="alert alert-info"
          >
            This student has already been evaluated. You can update the marks below.
          </div>

          <form @submit.prevent="submitEvaluation">

            <div class="mb-3">
              <label v-if="!evaluationData.rubrics?.length" class="form-label fw-semibold">
                Total Marks
                <span class="text-muted small">(Max: {{ evaluationData.max_marks }})</span>
              </label>
              <input
                type="number"
                class="form-control"
                v-model="totalMarks"
                :max="evaluationData.max_marks"
                min="0"
                step="0.5"
                placeholder="Enter total marks"
                :required="!evaluationData.rubrics?.length"
                v-if="!evaluationData.rubrics?.length"
              />
              <div v-else class="alert alert-light border">
                Total: <strong>{{ evaluationData.rubrics.reduce((sum, rubric) => sum + (Number(criterionScores[rubric.id]) || 0), 0) }}</strong> / {{ evaluationData.max_marks }}
              </div>
            </div>

            <div class="mb-4">
              <label class="form-label fw-semibold">Remarks</label>
              <textarea
                class="form-control"
                v-model="remarks"
                rows="4"
                placeholder="Enter remarks or feedback for the student..."
              ></textarea>
            </div>

            <div class="d-flex gap-2">
              <button
                type="submit"
                class="btn btn-primary"
                :disabled="submitting"
              >
                <span v-if="submitting">
                  <span class="spinner-border spinner-border-sm me-1"></span>
                  Submitting...
                </span>
                <span v-else>Submit Evaluation</span>
              </button>

              <button
                type="button"
                class="btn btn-outline-secondary"
                @click="router.back()"
              >
                Cancel
              </button>
            </div>

          </form>
        </div>
      </div>

    </template>

    <div v-else class="alert alert-danger">
      {{ errorMessage || 'Evaluation data not found.' }}
    </div>

  </div>
</template>
