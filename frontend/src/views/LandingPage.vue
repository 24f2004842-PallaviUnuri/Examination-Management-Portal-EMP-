
<script setup>
import { RouterLink } from 'vue-router'
</script>

<template>
  <div class="min-vh-100 bg-light">

    
    <nav class="navbar navbar-dark bg-primary">
      <div class="container">
        <RouterLink to="/" class="navbar-brand fw-bold">
          <i class="bi bi-book"></i> EMP
        </RouterLink>

        <RouterLink to="/login" class="btn btn-light rounded-pill px-4 fw-semibold shadow-sm">
          Login
        </RouterLink>
      </div>
    </nav>

    
    <section class="container text-center py-5">
      <h1 class="fw-bold text-primary mb-3">
        Examination Management Portal
      </h1>

      <p class="text-secondary">
        A centralized platform to simplify examination scheduling,
        slot booking and evaluation.
      </p>
    </section>

    
    <section class="container pb-4">
      <div class="text-center">
        <h3 class="fw-bold mb-3">About the Portal</h3>

        <p class="text-secondary">
          The Examination Management Portal (EMP) helps administrators,
          examiners and students manage examination activities through
          a single platform. It simplifies course management,
          examination scheduling, slot booking and evaluation.
        </p>
      </div>
    </section>

    
    <section class="container py-4">
      <h3 class="text-center fw-bold mb-4">
        Key Functionalities
      </h3>

      <div class="row g-4">

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 p-3 text-center">
            <h2 class="text-primary">
              <i class="bi bi-people"></i>
            </h2>
            <h5 class="fw-bold">User Management</h5>
            <p class="text-secondary">
              Manage administrator, examiner and student accounts.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 p-3 text-center">
            <h2 class="text-primary">
              <i class="bi bi-book"></i>
            </h2>
            <h5 class="fw-bold">Course Management</h5>
            <p class="text-secondary">
              Create and manage courses and examination details.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 p-3 text-center">
            <h2 class="text-primary">
              <i class="bi bi-calendar"></i>
            </h2>
            <h5 class="fw-bold">Slot Management</h5>
            <p class="text-secondary">
              Create examination slots and manage examiner availability.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 p-3 text-center">
            <h2 class="text-primary">
              <i class="bi bi-calendar-check"></i>
            </h2>
            <h5 class="fw-bold">Slot Booking</h5>
            <p class="text-secondary">
              Allow students to book and manage examination slots.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 p-3 text-center">
            <h2 class="text-primary">
              <i class="bi bi-clipboard-check"></i>
            </h2>
            <h5 class="fw-bold">Examination Evaluation</h5>
            <p class="text-secondary">
              Enable examiners to evaluate students and assign marks.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 p-3 text-center">
            <h2 class="text-primary">
              <i class="bi bi-envelope"></i>
            </h2>
            <h5 class="fw-bold">Email Communication</h5>
            <p class="text-secondary">
              Send automated emails for important examination
              and booking updates.
            </p>
          </div>
        </div>

      </div>
    </section>

    
    <section class="container py-5">
      <h3 class="text-center fw-bold mb-4">
        User Roles
      </h3>

      <div class="row justify-content-center g-4">

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 text-center p-4">
            <h2 class="text-primary">
              <i class="bi bi-shield-lock"></i>
            </h2>
            <h5 class="fw-bold">Admin</h5>
            <p class="text-secondary mb-0">
              Manages users, courses and examinations.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 text-center p-4">
            <h2 class="text-primary">
              <i class="bi bi-clipboard-check"></i>
            </h2>
            <h5 class="fw-bold">Examiner</h5>
            <p class="text-secondary mb-0">
              Manages availability, examination slots and evaluations.
            </p>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card h-100 shadow-sm border-0 text-center p-4">
            <h2 class="text-primary">
              <i class="bi bi-mortarboard"></i>
            </h2>
            <h5 class="fw-bold">Student</h5>
            <p class="text-secondary mb-0">
              Books examination slots and views results.
            </p>
          </div>
        </div>

      </div>
    </section>

    
    <footer class="text-center text-white bg-primary py-3">
      <p class="mb-0">
        Examination Management Portal © 2026
      </p>
    </footer>

  </div>
</template>
