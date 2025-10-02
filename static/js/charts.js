/**
 * Dental Clinic System - Chart Utilities
 * This file contains functions for creating and managing charts
 */

// Chart color palette
const chartColors = {
    primary: '#0d6efd',
    success: '#198754',
    info: '#0dcaf0',
    warning: '#ffc107',
    danger: '#dc3545',
    secondary: '#6c757d',
    light: '#f8f9fa',
    dark: '#212529',
    purple: '#6f42c1',
    pink: '#d63384',
    orange: '#fd7e14',
    teal: '#20c997'
};

/**
 * Creates a chart for appointments over time
 * @param {string} elementId - The ID of the canvas element
 * @param {Array} labels - Array of labels for the X axis
 * @param {Array} data - Array of data points
 * @param {string} period - The time period ('weekly', 'monthly', 'yearly')
 * @returns {Chart} The created Chart.js instance
 */
function createAppointmentsTimeChart(elementId, labels, data, period = 'monthly') {
    const ctx = document.getElementById(elementId).getContext('2d');
    
    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Appointments',
                data: data,
                fill: {
                    target: 'origin',
                    above: 'rgba(13, 110, 253, 0.1)'
                },
                borderColor: chartColors.primary,
                borderWidth: 2,
                pointBackgroundColor: chartColors.primary,
                tension: 0.2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            return 'Appointments: ' + context.raw;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Appointments'
                    },
                    ticks: {
                        precision: 0
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: period === 'weekly' ? 'Week' : period === 'monthly' ? 'Month' : 'Year'
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

/**
 * Creates a chart for treatment statistics
 * @param {string} elementId - The ID of the canvas element
 * @param {Array} labels - Array of treatment labels
 * @param {Array} data - Array of treatment counts
 * @returns {Chart} The created Chart.js instance
 */
function createTreatmentsChart(elementId, labels, data) {
    const ctx = document.getElementById(elementId).getContext('2d');
    
    const colors = [
        chartColors.primary,
        chartColors.success,
        chartColors.danger,
        chartColors.warning,
        chartColors.info,
        chartColors.purple
    ];
    
    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Number of Treatments',
                data: data,
                backgroundColor: colors.slice(0, labels.length),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',  // Horizontal bar chart
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Count: ' + context.raw;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Treatments'
                    },
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}

/**
 * Creates a radar chart for doctor performance comparison
 * @param {string} elementId - The ID of the canvas element
 * @param {Array} doctors - Array of doctor names
 * @param {Array} categories - Array of performance categories
 * @param {Array} datasets - Array of data sets for each doctor
 * @returns {Chart} The created Chart.js instance
 */
function createDoctorPerformanceChart(elementId, doctors, categories, datasets) {
    const ctx = document.getElementById(elementId).getContext('2d');
    
    const chartDatasets = doctors.map((doctor, index) => {
        const colors = [
            { bg: 'rgba(255, 99, 132, 0.2)', border: 'rgb(255, 99, 132)' },
            { bg: 'rgba(54, 162, 235, 0.2)', border: 'rgb(54, 162, 235)' },
            { bg: 'rgba(75, 192, 192, 0.2)', border: 'rgb(75, 192, 192)' },
            { bg: 'rgba(255, 206, 86, 0.2)', border: 'rgb(255, 206, 86)' },
            { bg: 'rgba(153, 102, 255, 0.2)', border: 'rgb(153, 102, 255)' }
        ];
        
        return {
            label: doctor,
            data: datasets[index],
            fill: true,
            backgroundColor: colors[index % colors.length].bg,
            borderColor: colors[index % colors.length].border,
            pointBackgroundColor: colors[index % colors.length].border,
            pointBorderColor: '#fff'
        };
    });
    
    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels: categories,
            datasets: chartDatasets
        },
        options: {
            responsive: true,
            elements: {
                line: {
                    borderWidth: 2
                }
            },
            scales: {
                r: {
                    angleLines: {
                        display: true
                    },
                    suggestedMin: 50,
                    suggestedMax: 100
                }
            }
        }
    });
}

/**
 * Creates a doughnut chart for patient demographics
 * @param {string} elementId - The ID of the canvas element
 * @param {Array} labels - Array of demographic labels
 * @param {Array} data - Array of counts for each demographic
 * @returns {Chart} The created Chart.js instance
 */
function createPatientDemographicsChart(elementId, labels, data) {
    const ctx = document.getElementById(elementId).getContext('2d');
    
    const colors = [
        chartColors.primary,
        chartColors.success,
        chartColors.warning,
        chartColors.danger,
        chartColors.info
    ];
    
    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors.slice(0, labels.length),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.raw || 0;
                            const total = context.dataset.data.reduce((acc, data) => acc + data, 0);
                            const percentage = Math.round((value / total) * 100);
                            return `${label}: ${percentage}% (${value} patients)`;
                        }
                    }
                }
            }
        }
    });
}

/**
 * Creates a chart for revenue analysis
 * @param {string} elementId - The ID of the canvas element
 * @param {Array} labels - Array of month labels
 * @param {Array} currentYearData - Array of data for current year
 * @param {Array} previousYearData - Array of data for previous year
 * @returns {Chart} The created Chart.js instance
 */
function createRevenueChart(elementId, labels, currentYearData, previousYearData) {
    const ctx = document.getElementById(elementId).getContext('2d');
    const currentYear = new Date().getFullYear();
    
    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: `${currentYear} Revenue`,
                data: currentYearData,
                backgroundColor: chartColors.primary,
                borderColor: chartColors.primary,
                borderWidth: 1
            }, {
                label: `${currentYear - 1} Revenue`,
                data: previousYearData,
                backgroundColor: chartColors.secondary,
                borderColor: chartColors.secondary,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.dataset.label || '';
                            const value = context.raw || 0;
                            return `${label}: $${value.toLocaleString()}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Revenue ($)'
                    },
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

/**
 * Utility function to download a chart as an image
 * @param {string} chartId - The ID of the chart canvas element
 * @param {string} filename - The filename for the downloaded image
 */
function downloadChart(chartId, filename) {
    const canvas = document.getElementById(chartId);
    const link = document.createElement('a');
    link.download = filename;
    link.href = canvas.toDataURL('image/png');
    link.click();
}

/**
 * Utility function to export all charts as a PDF
 * @param {Array} chartIds - Array of chart canvas element IDs
 * @param {string} filename - The filename for the downloaded PDF
 */
function exportChartsAsPDF(chartIds, filename = 'dental-clinic-reports.pdf') {
    // This function requires the jsPDF library to be loaded
    if (typeof jsPDF === 'undefined') {
        console.error('jsPDF library is not loaded.');
        return;
    }
    
    const pdf = new jsPDF();
    
    chartIds.forEach((chartId, index) => {
        const canvas = document.getElementById(chartId);
        const imgData = canvas.toDataURL('image/png');
        
        // Add a new page for charts after the first one
        if (index > 0) {
            pdf.addPage();
        }
        
        // Add chart image to PDF
        pdf.addImage(imgData, 'PNG', 10, 10, 190, 100);
    });
    
    // Save the PDF
    pdf.save(filename);
}
