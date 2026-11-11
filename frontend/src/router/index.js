import { createRouter, createWebHistory } from 'vue-router' 
import LoginView from '@/views/LoginView.vue' 
import LandingPage from '../views/LandingPage.vue' 
import AdminDashboard from '../views/admin/AdminDashboard.vue' 
import DashboardHome from '../views/admin/DashboardHome.vue' 
import AdminExaminerView from '../views/admin/AdminExaminerView.vue' 
import AdminExaminationView from '../views/admin/AdminExaminationView.vue' 
import AdminCourseView from '../views/admin/AdminCourseView.vue' 
import AdminReportsView from '../views/admin/AdminReportsView.vue' 
import ManageRubrics from '@/views/admin/ManageRubrics.vue' 
import CreateCourse from '@/views/admin/CreateCourse.vue' 
import CreateExamination from '@/views/admin/CreateExamination.vue' 
import EditExamination from '@/views/admin/EditExamination.vue' 
import StudentRegister from '@/views/StudentRegister.vue' 
import StudentDashboard from '@/views/student/StudentDashboard.vue' 
import StudentDashboardHome from '@/views/student/StudentDashboardHome.vue' 
import EditCourse from '@/views/admin/EditCourse.vue' 
import StudentAdmin from '@/views/admin/StudentAdmin.vue' 
import ManageExaminers from '@/views/admin/ManageExaminer.vue' 
import ExaminerDashboard from '@/views/examiner/ExaminerDashboard.vue' 
import ExaminerDashboardHome from '@/views/examiner/ExaminerDashboardHome.vue' 
import StudentExamSlots from '@/views/student/StudentExamSlots.vue' 
import ExaminationHistory from '@/views/student/ExaminationHistory.vue' 
import MyBookings from '@/views/student/MyBookings.vue' 
import BookedStudent from '@/views/examiner/BookedStudent.vue'
import StudentEvaluation from '@/views/examiner/StudentEvaluation.vue'
import AdminSlotsView from '@/views/admin/AdminSlotsView.vue'
import AdminBookingsView from '@/views/admin/AdminBookingsView.vue'
import AdminHistoryView from '@/views/admin/AdminHistoryView.vue'
import StudentProfile from '@/views/student/StudentProfile.vue'

const routes = [ 
  { path: '/', component: LandingPage }, 
  { path: '/login', component: LoginView }, 
  
  // Admin Dashboard (Correctly using Relative Paths)
  { 
    path: '/admin', 
    component: DashboardHome, 
    redirect: '/admin/dashboard', 
    children: [ 
      { path: 'dashboard', component: AdminDashboard }, 
      { path: 'examiners', component: AdminExaminerView }, 
      { path: 'examinations', component: AdminExaminationView }, 
      { path: 'courses', component: AdminCourseView }, 
      { path: 'reports', component: AdminReportsView }, 
      { path: 'course/create', component: CreateCourse }, 
      { path: 'examination/create', component: CreateExamination }, 
      { path: 'examination/:examId/rubrics', component: ManageRubrics }, 
      { path: 'examination/:examId', component: EditExamination }, 
      { path: 'course/:courseId', component: EditCourse }, 
      { path: 'students', component: StudentAdmin }, 
      { path: 'examination/:examId/examiners', component: ManageExaminers },
      { path: 'slots', component: AdminSlotsView },
      { path: 'bookings', component: AdminBookingsView },
      { path: 'history', component: AdminHistoryView },
    ] 
  }, 
  
  // Student Registration 
  { path: '/register', component: StudentRegister }, 
  { 
    path: '/student', 
    component: StudentDashboard, 
    redirect: '/student/dashboard', 
    children: [ 
      { path: 'dashboard', component: StudentDashboardHome }, 
      { path: 'examinations', name: 'AvailableExamination', component: () => import('@/views/student/AvailableExamination.vue') }, 
      { path: 'examinations/:exam_id/slots', name: 'StudentExamSlots', component: StudentExamSlots, meta: { requiresAuth: true, role: 'student' } }, 
      { path: 'history', component: ExaminationHistory }, 
      { path: 'bookings', component: MyBookings },
      { path: 'profile', component: StudentProfile }
    ] 
  }, 
  
  // Examiner Dashboard 
  { 
    path: '/examiner', 
    component: ExaminerDashboard, 
    redirect: '/examiner/dashboard',
    children: [ 
      { path: 'dashboard', component: ExaminerDashboardHome }, 
      { path: 'slots/:exam_id', name: 'SlotManagement', component: () => import('@/views/examiner/SlotManagement.vue') },
      { path: 'students', component: BookedStudent},
      { path: 'evaluate/:booking_id', name: 'StudentEvaluation', component: StudentEvaluation }
    ] 
  } 
] 

const router = createRouter({ 
  history: createWebHistory(import.meta.env.BASE_URL), 
  routes 
}) 

export default router
