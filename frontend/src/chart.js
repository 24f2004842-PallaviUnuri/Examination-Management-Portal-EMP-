import Chart from 'chart.js/auto'

export function createParticipationChart(canvas, months) {
  return new Chart(canvas, {
    type: 'line',
    data: {
      labels: months.map(item => item.month),
      datasets: [{
        label: 'Bookings',
        data: months.map(item => item.count),
        borderColor: 'blue'
      }]
    },
    options: { responsive: true }
  })
}

export function createPassFailChart(canvas, results) {
  return new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels: ['Pass', 'Fail'],
      datasets: [{
        data: [results.pass, results.fail],
        backgroundColor: ['green', 'red']
      }]
    },
    options: { responsive: true }
  })
}

export function createBookingsByExamChart(canvas, exams) {
  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels: exams.map(item => item.exam),
      datasets: [{
        label: 'Bookings',
        data: exams.map(item => item.count),
        backgroundColor: 'blue'
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true
    }
  })
}
