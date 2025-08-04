// File: static/js/jadwal.js

document.addEventListener('DOMContentLoaded', function() {
    const prayerTimesContainer = document.getElementById('prayer-times-container');
    const staticPrayerTimes = document.getElementById('static-prayer-times');

    // Sembunyikan waktu statis secara default
    if (staticPrayerTimes) {
        staticPrayerTimes.style.display = 'none';
    }

    // Tampilkan indikator loading (sudah ada di HTML)
    // prayerTimesContainer.innerHTML = ...

    fetch('/api/prayer_times')
        .then(response => {
            if (!response.ok) {
                // Tangani respons non-OK (misal: 404, 500)
                return response.json().then(err => { throw new Error(err.error || 'Network response was not ok'); });
            }
            return response.json();
        })
        .then(data => {
            if (data.error) {
                prayerTimesContainer.innerHTML = `<div class="alert alert-danger w-100">Gagal memuat jadwal salat: ${data.error}</div>`;
                // Tampilkan waktu statis sebagai fallback jika ada error
                if (staticPrayerTimes) {
                    staticPrayerTimes.style.display = 'flex'; // Gunakan flex untuk menjaga layout
                }
                return;
            }

            // Peta nama salat ke ikon Font Awesome
            const prayerIcons = {
                'Fajr': 'fas fa-cloud-moon', // Ikon subuh
                'Dhuhr': 'fas fa-sun',       // Ikon dzuhur (matahari)
                'Asr': 'fas fa-cloud-sun',   // Ikon ashar (matahari dengan awan)
                'Maghrib': 'fas fa-sun-set',  // Ganti ke 'fas fa-sun-set' (ikon matahari terbenam, jika tersedia di versi FA yang lebih baru)
                                            // ATAU, jika masih tidak muncul, coba 'fas fa-cloud-moon' atau 'fas fa-moon'
                                            // Untuk Font Awesome 5.15.4, 'fas fa-sunset' tidak ada.
                                            // Kita bisa pakai 'fas fa-cloud-moon' atau 'fas fa-sun' atau 'fas fa-moon' sebagai alternatif.
                                            // Mari kita coba 'fas fa-cloud-sun' (sama seperti Ashar) atau 'fas fa-moon'
                'Isha': 'fas fa-moon'        // Ikon isya (bulan)
            };

            // PERBAIKAN DI SINI: Menggunakan ikon yang lebih pasti ada untuk Maghrib
            // Saya akan pakai 'fas fa-cloud-moon' untuk Maghrib, mirip Subuh tapi bisa dibedakan nanti
            // Atau jika ingin ikon matahari terbenam, bisa coba 'fas fa-sun' atau 'fas fa-cloud-sun'
            // Paling aman, kita pakai 'fas fa-cloud-moon' atau 'fas fa-moon'
            const maghribIconClass = 'fas fa-cloud-moon'; // Atau 'fas fa-moon' atau 'fas fa-sun'
            
            prayerTimesContainer.innerHTML = `
                <div class="col-6 col-sm-4 col-md-2 mb-3">
                    <div class="prayer-time-card">
                        <i class="${prayerIcons.Fajr} prayer-icon"></i>
                        <h5 class="prayer-name">Subuh</h5>
                        <p class="prayer-time-value">${data.Fajr}</p>
                    </div>
                </div>
                <div class="col-6 col-sm-4 col-md-2 mb-3">
                    <div class="prayer-time-card">
                        <i class="${prayerIcons.Dhuhr} prayer-icon"></i>
                        <h5 class="prayer-name">Dzuhur</h5>
                        <p class="prayer-time-value">${data.Dhuhr}</p>
                    </div>
                </div>
                <div class="col-6 col-sm-4 col-md-2 mb-3">
                    <div class="prayer-time-card">
                        <i class="${prayerIcons.Asr} prayer-icon"></i>
                        <h5 class="prayer-name">Ashar</h5>
                        <p class="prayer-time-value">${data.Asr}</p>
                    </div>
                </div>
                <div class="col-6 col-sm-4 col-md-2 mb-3">
                    <div class="prayer-time-card">
                        <i class="${maghribIconClass} prayer-icon"></i> <!-- Menggunakan ikon yang sudah dipastikan ada -->
                        <h5 class="prayer-name">Maghrib</h5>
                        <p class="prayer-time-value">${data.Maghrib}</p>
                    </div>
                </div>
                <div class="col-6 col-sm-4 col-md-2 mb-3">
                    <div class="prayer-time-card">
                        <i class="${prayerIcons.Isha} prayer-icon"></i>
                        <h5 class="prayer-name">Isya</h5>
                        <p class="prayer-time-value">${data.Isha}</p>
                    </div>
                </div>
            `;
            // Tambahkan catatan tentang lokasi
            prayerTimesContainer.insertAdjacentHTML('afterend', '<p class="text-muted text-center mt-2">Jadwal salat untuk Tangerang Selatan, Banten, hari ini.</p>');

        })
        .catch(error => {
            console.error('Error fetching prayer times:', error);
            prayerTimesContainer.innerHTML = `<div class="alert alert-danger w-100">Gagal memuat jadwal salat. Silakan coba lagi nanti. (${error.message || error})</div>`;
            // Tampilkan waktu statis sebagai fallback jika ada error
            if (staticPrayerTimes) {
                staticPrayerTimes.style.display = 'flex';
            }
        });
});
