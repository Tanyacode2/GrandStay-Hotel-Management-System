/**
 * Hotel Booking Management System - Main JavaScript File
 * Handles dynamic interactions, date validations, and UI controls.
 */

document.addEventListener("DOMContentLoaded", () => {
    console.log("Hotel Booking Management System UI initialized.");

    // Highlight the active sidebar navigation link based on current URL path
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll(".sidebar-nav .nav-item");

    navLinks.forEach((link) => {
        if (link.getAttribute("href") === currentPath) {
            link.classList.add("active");
        }
    });

    // Auto-dismiss flash notifications after 5 seconds
    const alerts = document.querySelectorAll(".flash-alert");
    if (alerts.length > 0) {
        setTimeout(() => {
            alerts.forEach((alert) => {
                alert.style.transition = "opacity 0.5s ease";
                alert.style.opacity = "0";
                setTimeout(() => alert.remove(), 500);
            });
        }, 5000);
    }

    // Booking Modal
    const bookingModal = document.getElementById("bookingModal");
    const openBookingBtn = document.getElementById("openBookRoomModalBtn");
    const closeBookingBtn = document.getElementById("closeBookingModalBtn");

    if (bookingModal && openBookingBtn && closeBookingBtn) {

        openBookingBtn.addEventListener("click", () => {
            bookingModal.hidden = false;
        });

        closeBookingBtn.addEventListener("click", () => {
            bookingModal.hidden = true;
        });

        bookingModal.addEventListener("click", (event) => {
            if (event.target === bookingModal) {
                bookingModal.hidden = true;
            }
        });
    }

});
// GRANDSTAY BOOKING STATUS CHART
document.addEventListener("DOMContentLoaded", function () {

    const chartCanvas = document.getElementById("bookingStatusChart");

    if (!chartCanvas || typeof Chart === "undefined") {
        return;
    }

    const booked = Number(chartCanvas.dataset.booked);
    const active = Number(chartCanvas.dataset.active);
    const completed = Number(chartCanvas.dataset.completed);
    const cancelled = Number(chartCanvas.dataset.cancelled);

    new Chart(chartCanvas, {
        type: "doughnut",

        data: {
            labels: ["Booked", "Active", "Completed", "Cancelled"],

            datasets: [{
                data: [booked, active, completed, cancelled],

                backgroundColor: [
                    "#465b49",
                    "#b49a65",
                    "#8b9b83",
                    "#b56d63"
                ],

                borderWidth: 2,
                borderColor: "#ffffff"
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: true,

            plugins: {
                legend: {
                    position: "bottom"
                },

                title: {
                    display: true,
                    text: "Booking Distribution"
                }
            }
        }
    });

});