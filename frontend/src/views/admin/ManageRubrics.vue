<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api' // Change path to your actual API helper

const route = useRoute()
const router = useRouter()

const examId = route.params.examId

const criterion = ref({
    name: '',
    max_marks: 40,
    weightage: 1,
    description: ''
})
const examinations = ref([])
const errorMessage = ref('')
const rubrics = ref([])
const editingRubricId = ref(null);

async function createRubrics() {

    const payload = {
        name: criterion.value.name,
        max_marks: criterion.value.max_marks,
        weightage: criterion.value.weightage,
        description: criterion.value.description
    }

    console.log('Exam ID:', examId)
    console.log('Sending data:', payload)

    try {

        if (editingRubricId.value) {

            // Update existing rubric
            await api.put(
                `admin/rubrics/${editingRubricId.value}`,
                payload
            )

            alert('Rubric updated successfully!')

        } else {

            // Create new rubric
            await api.post(
                `admin/examinations/${examId}/rubrics`,
                payload
            )

            alert('Rubric created successfully!')

        }

        // Reset form
        criterion.value = {
            name: '',
            max_marks: 40,
            weightage: 1,
            description: ''
        }

        editingRubricId.value = null

        // Refresh rubric list
        fetchRubrics()

    } catch (error) {
        console.error('Error:', error)
        console.error('Backend response:', error.response?.data)

        alert(error.response?.data?.error || 'Unable to create rubric.')
    }
}

async function fetchRubrics() {
    try {
        const response = await api.get(
            `admin/examinations/${examId}/rubrics`
        )

        rubrics.value = response.data.rubrics

    } catch (error) {
        console.error('Error fetching rubrics:', error)
    }
}

function editRubric(rubric) {

    editingRubricId.value = rubric.id

    criterion.value = {
        name: rubric.name,
        max_marks: rubric.max_marks,
        weightage: rubric.weightage,
        description: rubric.description
    }

}

async function deleteRubric(rubricId) {

    const confirmDelete = confirm(
        'Are you sure you want to delete this rubric?'
    )

    if (!confirmDelete) {
        return
    }

    try {
        await api.delete(`admin/rubrics/${rubricId}`)

        alert('Rubric deleted successfully!')

        fetchRubrics()

    } catch (error) {
        console.error('Delete error:', error)

        alert(error.response?.data?.error || 'Unable to delete rubric.')
    }
}

function cancelEdit() {

    editingRubricId.value = null

    criterion.value = {
        name: '',
        max_marks: 40,
        weightage: 1,
        description: ''
    }

}

async function fetchExaminations() {
    try {
        const response = await api.get('/admin/examinations')
        examinations.value = response.data.examinations || []

    } catch (err) {
        console.error('Error fetching examinations:', err)
        errorMessage.value = err.response?.data?.error || 'Unable to fetch examinations.'
    }
}
const currentExam = computed(() => {
    return examinations.value.find(exam => exam.id == examId)
})
onMounted(() => {
    fetchExaminations()
    fetchRubrics()
})
</script>

<template>
    <div class="container-fluid py-3">

        <div class="mb-4">
            <h3>
                Rubrics creation for
                {{ currentExam?.name }}
                {{ currentExam?.course_name }}
            </h3>
            <p class="text-muted"> </p>
        </div>

        <h3 class="mb-2">Manage Rubrics</h3>
        <p class="text-muted mb-4">
            Add evaluation criteria for this examination.
        </p>

        <div class="card">
            <h5 class="mb-0">
                {{ editingRubricId ? 'Edit Criterion' : 'Add New Criterion' }}
            </h5>
            <div class="card-body">
                <form @submit.prevent="createRubrics">

                    <div class="row mb-3">
                        <div class="col-md-6">
                            <label class="form-label">Criterion Name *</label>
                            <input type="text" class="form-control" v-model="criterion.name" required>
                        </div>

                        <div class="col-md-3">
                            <label class="form-label">Max Marks *</label>
                            <input type="number" class="form-control" v-model.number="criterion.max_marks" min="1"
                                required>
                        </div>

                        <div class="col-md-3">
                            <label class="form-label">Weightage</label>
                            <input type="number" class="form-control" v-model.number="criterion.weightage" min="0.1"
                                step="0.1">
                        </div>
                    </div>



                    <div class="mb-3">
                        <label class="form-label">Description</label>
                        <textarea class="form-control" rows="3" v-model="criterion.description"></textarea>
                    </div>

                    <button type="submit" class="btn btn-primary">
                        {{ editingRubricId ? 'Update Criterion' : 'Add Criterion' }}
                    </button>

                    <button type="button" class="btn btn-outline-secondary">
                        <router-link to="/admin/examinations">Back</router-link>
                    </button>

                    <button v-if="editingRubricId" type="button" class="btn btn-secondary ms-2" @click="cancelEdit">
                        Cancel
                    </button>

                </form>
            </div>
        </div>


        <div class="mt-4">

            <!--Existing Rubrics-->

            <h4>Existing Rubrics</h4>

            <div v-for="rubric in rubrics" :key="rubric.id" class="card mb-3">

                <div class="card-body">

                    <h5>{{ rubric.name }}</h5>

                    <p>Maximum Marks: {{ rubric.max_marks }}</p>

                    <p>Weightage: {{ rubric.weightage }}</p>

                    <p>{{ rubric.description }}</p>

                    <div class="mt-3">

                        <button class="btn btn-warning btn-sm me-2" @click="editRubric(rubric)">
                            Edit
                        </button>

                        <button class="btn btn-danger btn-sm" @click="deleteRubric(rubric.id)">
                            Delete
                        </button>

                    </div>

                </div>

            </div>

        </div>

    </div>
</template>
