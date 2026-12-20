const $ = (selector) => document.querySelector(selector);
const authView = $("#auth-view");
const appView = $("#app-view");
const pageContent = $("#page-content");
const toast = $("#toast");

let accessToken = sessionStorage.getItem("war_ticket_token") || "";
let currentUser = null;
let socket = null;
let selectedSeats = new Set();
let toastTimeout;
let countdownTimer = null;

function applyTheme(theme) {
  const active = theme === "light" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", active);
  const toggle = $("#theme-toggle");
  if (toggle) toggle.textContent = active === "dark" ? "☀" : "☾";
  localStorage.setItem("war_ticket_theme", active);
}

function updateCountdowns() {
  document.querySelectorAll("[data-expires-at]").forEach((el) => {
    const raw = el.dataset.expiresAt;
    const normalized = raw && !/(?:Z|[+-]\d{2}:\d{2})$/i.test(raw) ? `${raw}Z` : raw;
    const remainingMs = new Date(normalized).getTime() - Date.now();
    if (!Number.isFinite(remainingMs) || remainingMs <= 0) {
      el.textContent = "Waktu habis (muat ulang untuk status terbaru)";
      return;
    }
    const totalSec = Math.floor(remainingMs / 1000);
    const min = String(Math.floor(totalSec / 60)).padStart(2, "0");
    const sec = String(totalSec % 60).padStart(2, "0");
    el.textContent = `Sisa waktu bayar: ${min}:${sec}`;
  });
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

function showToast(message, isError = false) {
  toast.textContent = message;
  toast.className = isError ? "toast visible error" : "toast visible";
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => { toast.className = "toast"; }, 3200);
}

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
  if (options.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";

  const response = await fetch(path, { ...options, headers });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401 && accessToken) logout(false);
    throw new Error(data.detail || `Request gagal (${response.status})`);
  }
  return data;
}

function money(value) {
  return new Intl.NumberFormat("id-ID", {
    style: "currency", currency: "IDR", maximumFractionDigits: 0
  }).format(Number(value || 0));
}

function dateTime(value) {
  if (!value) return "-";
  const normalizedValue = typeof value === "string"
    && !/(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
    ? `${value}Z`
    : value;
  return new Date(normalizedValue).toLocaleString("id-ID", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Makassar"
  });
}

function setAuthMode(mode) {
  document.querySelectorAll("[data-auth-mode]").forEach((button) => {
    button.classList.toggle("active", button.dataset.authMode === mode);
  });
  $("#login-form").hidden = mode !== "login";
  $("#register-form").hidden = mode !== "register";
  $("#auth-message").textContent = "";
}

function showAuthenticatedApp() {
  authView.hidden = true;
  appView.hidden = false;
  $("#logout-button").hidden = false;
  $("#user-label").textContent = `${currentUser.name} · ${currentUser.role}`;
  document.querySelectorAll(".admin-only").forEach((element) => {
    element.hidden = currentUser.role !== "admin";
  });
  navigate("dashboard");
}

async function login(email, password) {
  const result = await api("/users/login", {
    method: "POST",
    body: JSON.stringify({ email, password })
  });
  accessToken = result.access_token;
  sessionStorage.setItem("war_ticket_token", accessToken);
  currentUser = await api("/users/me");
  showAuthenticatedApp();
}

function logout(showMessage = true) {
  accessToken = "";
  currentUser = null;
  sessionStorage.removeItem("war_ticket_token");
  if (socket) {
    socket.close();
    socket = null;
  }
  appView.hidden = true;
  authView.hidden = false;
  $("#logout-button").hidden = true;
  $("#user-label").textContent = "";
  if (showMessage) showToast("Anda sudah keluar.");
}

function pageHeader(eyebrow, title, description = "") {
  return `<div class="page-heading"><div><p class="eyebrow">${eyebrow}</p><h1>${title}</h1><p class="muted">${description}</p></div></div>`;
}

function statCard(label, value, detail = "") {
  return `<article class="stat-card"><span>${label}</span><strong>${value}</strong><small>${detail}</small></article>`;
}

async function navigate(page) {
  if (!currentUser) return;
  document.querySelectorAll(".nav-item").forEach((button) => {
    button.classList.toggle("active", button.dataset.page === page);
  });
  if (socket && page !== "realtime") {
    socket.close();
    socket = null;
  }
  if (countdownTimer) {
    clearInterval(countdownTimer);
    countdownTimer = null;
  }
  pageContent.innerHTML = '<div class="loading-panel">Memuat data...</div>';
  try {
    if (page === "dashboard") await renderDashboard();
    else if (page === "movies") await renderMovies();
    else if (page === "showtimes") await renderShowtimes();
    else if (page === "queues") await renderQueues();
    else if (page === "bookings") await renderBookings();
    else if (page === "tickets") await renderTickets();
    else if (page === "evaluator") renderEvaluator();
    else if (page === "admin") await renderAdmin();
    else if (page === "reports") await renderReports();
    else if (page === "audit") await renderAudit();
    else if (page === "realtime") renderRealtime();
  } catch (error) {
    pageContent.innerHTML = `<div class="notice error">${escapeHtml(error.message)}</div>`;
  }
}

async function renderDashboard() {
  const data = await api("/dashboard/me");
  const recent = data.recent_bookings.length
    ? data.recent_bookings.map((booking) => `
      <tr><td>#${booking.id}</td><td>Jadwal #${booking.showtime_id}</td>
      <td><span class="status-tag">${escapeHtml(booking.status)}</span></td>
      <td>${money(booking.total_price)}</td><td>${dateTime(booking.booking_time)}</td></tr>`).join("")
    : '<tr><td colspan="5" class="empty-cell">Belum ada pemesanan.</td></tr>';

  pageContent.innerHTML = pageHeader("DASHBOARD", `Halo, ${escapeHtml(data.user.name)}`,
    "Ringkasan akun dan aktivitas pemesanan tiket Anda.") +
    `<div class="stats-grid">${statCard("Total pemesanan", data.total_bookings)}
      ${statCard("Total tiket", data.total_tickets)}
      ${statCard("Jenis akun", escapeHtml(data.user.role), "Akses sesuai peran akun")}</div>
      <section class="panel"><div class="panel-heading"><h2>Pemesanan terbaru</h2>
      <button class="button button-small" data-go="bookings">Lihat semua</button></div>
      <div class="table-wrap"><table><thead><tr><th>Booking</th><th>Jadwal</th><th>Status</th><th>Total</th><th>Waktu</th></tr></thead>
      <tbody>${recent}</tbody></table></div></section>`;
}

async function renderMovies() {
  const movies = await api("/movies/");
  const cards = movies.map((movie) => `
    <article class="movie-card">
      <div class="movie-poster">${escapeHtml((movie.title || "F").slice(0, 1).toUpperCase())}</div>
      <div class="movie-info"><span class="status-tag">${escapeHtml(movie.status)}</span>
      <h2>${escapeHtml(movie.title)}</h2><p>${escapeHtml(movie.genre)} · ${movie.duration} menit</p>
      <p class="muted">${escapeHtml(movie.description || "Belum ada deskripsi.")}</p></div>
    </article>`).join("");
  pageContent.innerHTML = pageHeader("KATALOG", "Daftar film", "Film yang tersedia pada sistem.") +
    (cards ? `<div class="movie-grid">${cards}</div>` : '<div class="empty-panel">Belum ada film yang tersedia.</div>');
}

async function renderShowtimes() {
  const [showtimes, movies, myQueues] = await Promise.all([
    api("/showtimes/"),
    api("/movies/"),
    api("/queues/my")
  ]);
  const movieMap = new Map(movies.map((movie) => [movie.id, movie.title]));
  const openQueueByShowtime = new Map(
    myQueues
      .filter((q) => ["waiting", "active"].includes(q.status))
      .map((q) => [q.showtime_id, q])
  );
  const cards = showtimes.map((showtime) => {
    const myQueue = openQueueByShowtime.get(showtime.id);
    const queueInfo = myQueue
      ? myQueue.status === "active"
        ? `<p class="muted small">Antrian #${myQueue.queue_number} (${escapeHtml(myQueue.queue_code)}) · <strong>Giliran Aktif</strong></p>`
        : `<p class="muted small">Antrian #${myQueue.queue_number} · Menunggu (${myQueue.ahead_count} di depan, giliran aktif #${myQueue.active_turn_number ?? "-"})</p>`
      : `<p class="muted small">Belum memiliki nomor antrian untuk sesi ini.</p>`;
    const actionBtn = myQueue?.status === "active"
      ? `<button class="button button-primary" data-select-showtime="${showtime.id}">Pilih kursi</button>`
      : myQueue?.status === "waiting"
        ? `<button class="button button-quiet" data-select-showtime="${showtime.id}">Cek giliran</button>`
        : `<button class="button button-primary" data-join-queue="${showtime.id}">Ambil antrian</button>`;
    return `
    <article class="showtime-card">
      <div><p class="eyebrow">JADWAL #${showtime.id}</p><h2>${escapeHtml(movieMap.get(showtime.movie_id) || "Film")}</h2>
      <p>${escapeHtml(showtime.studio)} · ${showtime.total_seats} kursi</p>
      <p class="muted">${dateTime(showtime.start_time)} – ${dateTime(showtime.end_time)}</p>
      ${queueInfo}</div>
      <div class="showtime-action"><strong>${money(showtime.price)}</strong>
      ${actionBtn}</div>
    </article>`;
  }).join("");
  pageContent.innerHTML = pageHeader("PEMESANAN", "Jadwal & kursi", "Ambil nomor antrian terlebih dahulu, lalu pilih kursi saat giliran Anda aktif.") +
    (cards ? `<div class="stack">${cards}</div>` : '<div class="empty-panel">Belum ada jadwal tayang.</div>');
}

async function selectShowtime(showtimeId) {
  const [showtime, seatData, movies, queueStatus] = await Promise.all([
    api(`/showtimes/${showtimeId}`),
    api(`/showtimes/${showtimeId}/seats`),
    api("/movies/"),
    api(`/queues/showtime/${showtimeId}/status`)
  ]);
  const movie = movies.find((item) => item.id === showtime.movie_id);
  const myQueue = queueStatus.my_queue;

  if (!myQueue || myQueue.status !== "active") {
    const queueDetails = myQueue
      ? `<p>Nomor antrian Anda: <strong>#${myQueue.queue_number}</strong> (${escapeHtml(myQueue.queue_code)}) · Status: <span class="status-tag">${escapeHtml(myQueue.status)}</span></p>
         <p class="muted">Giliran aktif saat ini: <strong>#${queueStatus.current_active_number ?? "-"}</strong> · Antrian di depan Anda: <strong>${myQueue.ahead_count}</strong></p>
         <div class="button-row">
           <button class="button button-primary" data-select-showtime="${showtimeId}">Perbarui status giliran</button>
           <button class="button button-danger" data-cancel-queue="${myQueue.id}" data-return-showtime="${showtimeId}">Batalkan antrian</button>
         </div>`
      : `<p>Anda belum memiliki nomor antrian aktif untuk sesi film ini. Ambil nomor antrian untuk masuk giliran pemesanan kursi.</p>
         <button class="button button-primary" data-join-queue="${showtimeId}">Ambil Nomor Antrian</button>`;

    pageContent.innerHTML = pageHeader("ANTRIAN SESI", escapeHtml(movie?.title || "Antrian"),
      `${escapeHtml(showtime.studio)} · ${dateTime(showtime.start_time)} · ${money(showtime.price)} per kursi`) +
      `<section class="panel"><h2>Status Antrian War Ticket</h2>
       <p class="muted small">Giliran aktif: ${queueStatus.active_turn_numbers.length ? queueStatus.active_turn_numbers.map((n) => `#${n}`).join(", ") : "-"} · Menunggu: ${queueStatus.waiting_count}</p>
       ${queueDetails}</section>
       <button class="button button-quiet" data-go="showtimes">← Kembali ke jadwal</button>`;
    return;
  }

  selectedSeats = new Set();
  const seatButtons = seatData.seats.map((seat) => {
    const stateLabel = seat.payment_status === "lunas" ? "Lunas" : seat.payment_status === "locked" ? "Terkunci" : "Tersedia";
    return `<button type="button" class="seat ${seat.status} ${seat.payment_status || ""}" data-seat="${escapeHtml(seat.seat_number)}"
      title="${escapeHtml(seat.seat_number)} (${stateLabel})"
      ${seat.status === "booked" ? "disabled" : ""}>${escapeHtml(seat.seat_number)}</button>`;
  }).join("");

  pageContent.innerHTML = pageHeader("PILIH KURSI", escapeHtml(movie?.title || "Pilih kursi"),
    `${escapeHtml(showtime.studio)} · ${dateTime(showtime.start_time)} · ${money(showtime.price)} per kursi · Antrian Aktif #${myQueue.queue_number}`) +
    `<section class="panel seat-panel"><div class="screen-label">LAYAR BIOSKOP</div>
      <div id="seat-grid" class="seat-grid">${seatButtons}</div>
      <div class="seat-legend"><span><i class="seat available"></i> Tersedia</span><span><i class="seat selected"></i> Dipilih</span><span><i class="seat locked"></i> Terkunci</span><span><i class="seat lunas"></i> Lunas</span></div>
      <div class="booking-summary"><span id="seat-summary">Belum ada kursi dipilih</span>
      <strong id="seat-total">${money(0)}</strong><button id="confirm-booking" class="button button-primary" disabled>Pesan kursi</button></div>
      <p class="muted small">Ketersediaan diperiksa ulang oleh server saat pemesanan untuk mencegah kursi dipesan ganda.</p>
    </section><button class="button button-quiet" data-go="showtimes">← Kembali ke jadwal</button>`;

  $("#seat-grid").addEventListener("click", (event) => {
    const button = event.target.closest("[data-seat]");
    if (!button || button.disabled) return;
    const seat = button.dataset.seat;
    if (selectedSeats.has(seat)) selectedSeats.delete(seat);
    else selectedSeats.add(seat);
    button.classList.toggle("selected", selectedSeats.has(seat));
    $("#seat-summary").textContent = selectedSeats.size
      ? `${selectedSeats.size} kursi: ${Array.from(selectedSeats).join(", ")}`
      : "Belum ada kursi dipilih";
    $("#seat-total").textContent = money(selectedSeats.size * Number(showtime.price));
    $("#confirm-booking").disabled = selectedSeats.size === 0;
  });

  $("#confirm-booking").addEventListener("click", async () => {
    const button = $("#confirm-booking");
    button.disabled = true;
    button.textContent = "Memproses...";
    try {
      const result = await api("/bookings/", {
        method: "POST",
        body: JSON.stringify({
          user_id: currentUser.id,
          showtime_id: showtimeId,
          seat_numbers: Array.from(selectedSeats)
        })
      });
      showToast(`Pemesanan #${result.id} berhasil dibuat.`);
      await navigate("bookings");
    } catch (error) {
      showToast(error.message, true);
      await selectShowtime(showtimeId);
    }
  });
}

async function renderQueues() {
  const queues = await api("/queues/my");
  const rows = queues.map((q) => `
    <article class="booking-card"><div class="panel-heading"><div><p class="eyebrow">${escapeHtml(q.queue_code)}</p>
      <h2>Antrian #${q.queue_number} · Jadwal #${q.showtime_id}</h2></div>
      <span class="status-tag ${q.status === "active" || q.status === "completed" ? "success" : ["cancelled", "expired"].includes(q.status) ? "danger" : ""}">${escapeHtml(q.status)}</span></div>
      <p class="muted small">Giliran aktif saat ini: #${q.active_turn_number ?? "-"} · Di depan Anda: ${q.ahead_count}</p>
      <div class="button-row">
        ${q.status === "active" ? `<button class="button button-primary" data-select-showtime="${q.showtime_id}">Pilih kursi sekarang</button>` : ""}
        ${["waiting", "active"].includes(q.status) ? `<button class="button button-danger" data-cancel-queue="${q.id}">Batalkan antrian</button>` : ""}
      </div>
    </article>`).join("");
  pageContent.innerHTML = pageHeader("ANTRIAN", "Antrian saya", "Pantau nomor antrian dan giliran aktif Anda untuk setiap sesi jadwal.") +
    (rows || '<div class="empty-panel">Anda belum mengambil nomor antrian. Buka menu Jadwal & kursi untuk mengambil antrian.</div>');
}

function renderEvaluator() {
  pageContent.innerHTML = pageHeader("AI EVALUATOR", "Evaluasi otomatis", "Simulasi AI Evaluator berbasis abstraksi IAIEvaluator dan skema Pydantic GradingSummary.") +
    `<section class="panel"><form id="evaluator-form" class="form-stack">
      <label>Jawaban / Ulasan Pengguna<textarea name="answer" rows="3" required placeholder="Contoh: Film sangat seru, gambar jernih dan jadwal tepat waktu."></textarea></label>
      <label>Referensi Penilaian<textarea name="reference" rows="2" required placeholder="Contoh: Film seru gambar jernih jadwal tepat waktu"></textarea></label>
      <button class="button button-primary" type="submit">Evaluasi sekarang</button>
    </form><div id="evaluator-result" class="notice" hidden></div></section>`;

  $("#evaluator-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const resultBox = $("#evaluator-result");
    try {
      const data = await api("/ai-evaluation/evaluate", {
        method: "POST",
        body: JSON.stringify({
          answer: form.get("answer"),
          reference: form.get("reference")
        })
      });
      resultBox.hidden = false;
      resultBox.className = "notice";
      resultBox.innerHTML = `<strong>Grade: ${escapeHtml(data.grade)}</strong> · Skor kemiripan: ${Number(data.similarity_score).toFixed(2)}<br>${escapeHtml(data.notes)}`;
    } catch (error) {
      resultBox.hidden = false;
      resultBox.className = "notice error";
      resultBox.textContent = error.message;
    }
  });
}

async function renderBookings() {
  const bookings = await api("/bookings/my");
  const rows = await Promise.all(bookings.map(async (booking) => {
    const [tickets, payments] = await Promise.all([
      api(`/tickets/booking/${booking.id}`),
      api(`/payments/booking/${booking.id}`)
    ]);
    const paymentHistory = payments.map((payment) => `<p class="muted small">Pembayaran ${escapeHtml(payment.payment_method)}: ${escapeHtml(payment.status)} · ${escapeHtml(payment.transaction_reference)}</p>`).join("");
    const paymentAction = booking.status === "pending"
      ? `<div class="button-row">
          <select id="pay-method-${booking.id}" class="select-inline" aria-label="Metode pembayaran">
            <option value="qris">QRIS</option>
            <option value="virtual_account">Virtual Account</option>
            <option value="bank_transfer">Transfer Bank</option>
            <option value="e_wallet">E-Wallet</option>
          </select>
          <button class="button button-primary" data-pay-booking="${booking.id}" data-pay-result="success">Bayar sekarang</button>
          <button class="button button-danger" data-pay-booking="${booking.id}" data-pay-result="failed">Simulasikan gagal</button>
          <button class="button button-quiet" data-cancel-booking="${booking.id}">Batalkan pesanan</button>
        </div>`
      : "";
    return `<article class="booking-card"><div class="panel-heading"><div><p class="eyebrow">BOOKING #${booking.id}</p>
      <h2>Jadwal #${booking.showtime_id}</h2></div><span class="status-tag ${booking.status === "confirmed" ? "success" : ["cancelled", "expired"].includes(booking.status) ? "danger" : ""}">${escapeHtml(booking.status)}</span></div>
      <p>${dateTime(booking.booking_time)} · ${money(booking.total_price)}</p>
      ${booking.status === "pending" && booking.expires_at ? `<p class="countdown-badge" data-expires-at="${escapeHtml(booking.expires_at)}">Batas pembayaran: ${dateTime(booking.expires_at)}</p>` : ""}
      ${paymentHistory}${paymentAction}
      <div class="ticket-codes">${tickets.map((ticket) => `<span>${escapeHtml(ticket.seat_number)} · ${escapeHtml(ticket.ticket_code)}</span>`).join("")}</div>
      </article>`;
  }));
  pageContent.innerHTML = pageHeader("AKUN SAYA", "Pemesanan saya", "Daftar pemesanan dan kode tiket yang telah diterbitkan.") +
    (rows.length ? `<div class="stack">${rows.join("")}</div>` : '<div class="empty-panel">Anda belum memiliki pemesanan.</div>');
  updateCountdowns();
  if (countdownTimer) clearInterval(countdownTimer);
  countdownTimer = setInterval(updateCountdowns, 1000);
}

async function renderTickets() {
  const tickets = await api("/tickets/");
  const cards = tickets.map((ticket) => `
    <article class="ticket-card"><div><p class="eyebrow">E-TICKET · BOOKING #${ticket.booking_id}</p>
      <h2>Kursi ${escapeHtml(ticket.seat_number)}</h2><p class="muted">Diterbitkan ${dateTime(ticket.issued_at)}</p></div>
      <div class="ticket-code"><small>KODE TIKET</small><strong>${escapeHtml(ticket.ticket_code)}</strong></div></article>`).join("");
  pageContent.innerHTML = pageHeader("TIKET DIGITAL", "Tiket saya", "Simpan kode tiket ini untuk kebutuhan demonstrasi pemesanan.") +
    (cards ? `<div class="stack">${cards}</div>` : '<div class="empty-panel">Belum ada tiket yang diterbitkan.</div>');
}

async function renderAdmin() {
  if (currentUser.role !== "admin") throw new Error("Halaman ini hanya dapat diakses admin.");
  const [summary, movies, showtimes] = await Promise.all([
    api("/dashboard/admin"), api("/movies/"), api("/showtimes/")
  ]);
  pageContent.innerHTML = pageHeader("AREA ADMIN", "Dashboard admin", "Ringkasan sistem dan pengelolaan data utama.") +
    `<div class="stats-grid">${statCard("Pengguna", summary.total_users)}
      ${statCard("Film", summary.total_movies)}${statCard("Jadwal", summary.total_showtimes)}
      ${statCard("Pemesanan", summary.total_bookings)}${statCard("Tiket", summary.total_tickets)}
      ${statCard("Pendapatan terkonfirmasi", money(summary.confirmed_booking_revenue))}</div>
      <section class="panel"><h2>Tambah film</h2><form id="movie-form" class="form-grid">
        <label>Judul<input name="title" required maxlength="150"></label>
        <label>Genre<input name="genre" required maxlength="100"></label>
        <label>Durasi (menit)<input name="duration" type="number" min="1" required></label>
        <label>Status<select name="status"><option value="active">Aktif</option><option value="inactive">Tidak aktif</option></select></label>
        <label class="span-all">Deskripsi<textarea name="description" rows="2"></textarea></label>
        <button class="button button-primary" type="submit">Simpan film</button></form></section>
      <section class="panel"><h2>Tambah jadwal</h2><form id="showtime-form" class="form-grid">
        <label>Film<select name="movie_id" required>${movies.map((movie) => `<option value="${movie.id}">${escapeHtml(movie.title)}</option>`).join("")}</select></label>
        <label>Studio<input name="studio" required maxlength="50" placeholder="Studio 1"></label>
        <label>Mulai<input name="start_time" type="datetime-local" required></label>
        <label>Selesai<input name="end_time" type="datetime-local" required></label>
        <label>Harga tiket<input name="price" type="number" min="1" required></label>
        <label>Jumlah kursi<input name="total_seats" type="number" min="1" value="100" required></label>
        <button class="button button-primary" type="submit">Simpan jadwal</button></form></section>
      <section class="panel"><h2>Data film</h2><div class="table-wrap"><table><thead><tr><th>Judul</th><th>Genre</th><th>Durasi</th><th>Status</th><th>Aksi</th></tr></thead><tbody>
      ${movies.map((movie) => `<tr><td>${escapeHtml(movie.title)}</td><td>${escapeHtml(movie.genre)}</td><td>${movie.duration} menit</td><td>${escapeHtml(movie.status)}</td>
      <td><button class="button button-quiet button-small" data-edit-movie="${movie.id}">Edit</button> <button class="button button-danger button-small" data-delete-movie="${movie.id}">Hapus</button></td></tr>`).join("")}</tbody></table></div></section>
      <section class="panel"><h2>Jadwal tayang</h2><div class="table-wrap"><table><thead><tr><th>Film ID</th><th>Studio</th><th>Mulai</th><th>Harga</th><th>Kapasitas</th><th>Aksi</th></tr></thead><tbody>
      ${showtimes.map((item) => `<tr><td>${item.movie_id}</td><td>${escapeHtml(item.studio)}</td><td>${dateTime(item.start_time)}</td><td>${money(item.price)}</td><td>${item.total_seats}</td><td><button class="button button-quiet button-small" data-edit-showtime="${item.id}">Edit harga</button> <button class="button button-danger button-small" data-delete-showtime="${item.id}">Hapus</button></td></tr>`).join("")}</tbody></table></div></section>`;

  $("#movie-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await api("/movies/", { method: "POST", body: JSON.stringify({
        title: form.get("title"), genre: form.get("genre"),
        duration: Number(form.get("duration")), status: form.get("status"),
        description: form.get("description") || null
      })});
      showToast("Film berhasil ditambahkan.");
      await renderAdmin();
    } catch (error) { showToast(error.message, true); }
  });

  $("#showtime-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await api("/showtimes/", { method: "POST", body: JSON.stringify({
        movie_id: Number(form.get("movie_id")), studio: form.get("studio"),
        start_time: new Date(form.get("start_time")).toISOString(),
        end_time: new Date(form.get("end_time")).toISOString(),
        price: Number(form.get("price")), total_seats: Number(form.get("total_seats"))
      })});
      showToast("Jadwal berhasil ditambahkan.");
      await renderAdmin();
    } catch (error) { showToast(error.message, true); }
  });
}

async function renderReports() {
  if (currentUser.role !== "admin") throw new Error("Halaman ini hanya dapat diakses admin.");
  const data = await api("/reports/summary");
  const statuses = Object.entries(data.booking_statuses || {}).map(([status, total]) =>
    "<tr><td>" + escapeHtml(status) + "</td><td>" + total + "</td></tr>"
  ).join("");
  pageContent.innerHTML = pageHeader("LAPORAN", "Ringkasan laporan", "Statistik jumlah data dan pemesanan terkonfirmasi.") +
    "<div class=\"stats-grid\">" +
    statCard("Pengguna", data.total_users) + statCard("Film", data.total_movies) +
    statCard("Jadwal", data.total_showtimes) + statCard("Pemesanan", data.total_bookings) +
    statCard("Tiket", data.total_tickets) + statCard("Pendapatan terkonfirmasi", money(data.confirmed_booking_revenue)) +
    "</div><section class=\"panel\"><h2>Status pemesanan</h2><div class=\"table-wrap\"><table>" +
    "<thead><tr><th>Status</th><th>Jumlah</th></tr></thead><tbody>" +
    (statuses || "<tr><td colspan=\"2\" class=\"empty-cell\">Belum ada data pemesanan.</td></tr>") +
    "</tbody></table></div><p class=\"muted small\">Dibuat: " + dateTime(data.generated_at) + "</p></section>";
}

async function renderAudit() {
  if (currentUser.role !== "admin") throw new Error("Halaman ini hanya dapat diakses admin.");
  const data = await api("/audit-logs");
  const rows = data.history.slice(0, 50).map((entry) => `
    <tr><td>${escapeHtml(entry.ip_address)}</td><td>${escapeHtml(entry.endpoint)}</td>
    <td><span class="status-tag">${entry.status_code}</span></td></tr>`).join("");
  const groupedEndpoints = Object.entries(data.endpoints_by_status || {}).map(([status, endpoints]) =>
    `<tr><td>${status}</td><td>${endpoints.map(escapeHtml).join(", ")}</td></tr>`
  ).join("");
  pageContent.innerHTML = pageHeader("PEMANTAUAN", "Audit log", "Riwayat request yang tercatat oleh sistem.") +
    `<div class="stats-grid">${statCard("Total request", data.total_requests)}
      ${statCard("IP unik", data.unique_ip_count)}
      ${statCard("Status 200", data.requests_by_status["200"] || 0)}</div>
      <section class="panel"><h2>Endpoint berdasarkan status HTTP</h2><div class="table-wrap"><table><thead><tr><th>Status</th><th>Endpoint</th></tr></thead><tbody>${groupedEndpoints || "<tr><td colspan=\"2\">Belum ada aktivitas.</td></tr>"}</tbody></table></div></section>
      <section class="panel"><h2>50 aktivitas terbaru</h2><div class="table-wrap"><table><thead><tr><th>IP</th><th>Endpoint</th><th>Status</th></tr></thead><tbody>${rows}</tbody></table></div></section>`;
}

function renderRealtime() {
  pageContent.innerHTML = pageHeader("WEBSOCKET", "Monitoring real-time", "Jumlah klien online, event koneksi, dan heartbeat server setiap lima detik.") +
    `<section class="panel"><div class="realtime-top"><div><span class="eyebrow">PENGGUNA ONLINE</span><strong id="online-count">0</strong></div>
    <span id="ws-state" class="status-tag">Menghubungkan...</span></div><div id="ws-history" class="event-list"></div></section>`;
  const protocol = location.protocol === "https:" ? "wss:" : "ws:";
  socket = new WebSocket(`${protocol}//${location.hostname}:8765`);
  socket.onopen = () => { $("#ws-state").textContent = "Terhubung"; $("#ws-state").className = "status-tag success"; };
  socket.onmessage = (message) => {
    const event = JSON.parse(message.data);
    $("#online-count").textContent = event.online_count;
    const item = document.createElement("div");
    item.className = "event-row";
    const label = document.createElement("strong");
    label.textContent = event.event;
    const time = document.createElement("span");
    time.textContent = dateTime(event.timestamp);
    item.append(label, time);
    $("#ws-history").prepend(item);
  };
  socket.onerror = () => { $("#ws-state").textContent = "Kesalahan koneksi"; $("#ws-state").className = "status-tag danger"; };
  socket.onclose = () => {
    const state = $("#ws-state");
    if (state) { state.textContent = "Terputus"; state.className = "status-tag danger"; }
  };
}

document.querySelectorAll("[data-auth-mode]").forEach((button) => {
  button.addEventListener("click", () => setAuthMode(button.dataset.authMode));
});

$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  $("#auth-message").textContent = "Sedang masuk...";
  try { await login(form.get("email"), form.get("password")); }
  catch (error) { $("#auth-message").textContent = error.message; }
});

$("#register-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  $("#auth-message").textContent = "Membuat akun...";
  try {
    await api("/users/register", { method: "POST", body: JSON.stringify({
      name: form.get("name"), email: form.get("email"), password: form.get("password")
    })});
    await login(form.get("email"), form.get("password"));
  } catch (error) { $("#auth-message").textContent = error.message; }
});

$("#logout-button").addEventListener("click", () => logout());
const themeToggle = $("#theme-toggle");
if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(next);
  });
}
applyTheme(localStorage.getItem("war_ticket_theme") || "dark");
$("#app-nav").addEventListener("click", (event) => {
  const button = event.target.closest("[data-page]");
  if (button) navigate(button.dataset.page);
});
pageContent.addEventListener("click", async (event) => {
  const go = event.target.closest("[data-go]");
  if (go) return navigate(go.dataset.go);
  const select = event.target.closest("[data-select-showtime]");
  if (select) return selectShowtime(Number(select.dataset.selectShowtime));
  const joinQueue = event.target.closest("[data-join-queue]");
  if (joinQueue) {
    const showtimeId = Number(joinQueue.dataset.joinQueue);
    try {
      const q = await api("/queues/join", {
        method: "POST",
        body: JSON.stringify({ showtime_id: showtimeId })
      });
      showToast(`Nomor antrian #${q.queue_number} (${q.status}) berhasil diambil.`);
      await selectShowtime(showtimeId);
    } catch (error) { showToast(error.message, true); }
    return;
  }
  const cancelQueue = event.target.closest("[data-cancel-queue]");
  if (cancelQueue && confirm("Batalkan nomor antrian ini?")) {
    try {
      await api(`/queues/${cancelQueue.dataset.cancelQueue}`, { method: "DELETE" });
      showToast("Nomor antrian dibatalkan.");
      const returnShowtime = cancelQueue.dataset.returnShowtime;
      if (returnShowtime) await selectShowtime(Number(returnShowtime));
      else await renderQueues();
    } catch (error) { showToast(error.message, true); }
    return;
  }
  const cancelBooking = event.target.closest("[data-cancel-booking]");
  if (cancelBooking && confirm("Batalkan pesanan ini dan lepaskan kursi?")) {
    try {
      await api(`/bookings/${cancelBooking.dataset.cancelBooking}/cancel`, { method: "POST" });
      showToast("Pesanan dibatalkan dan kursi dilepas kembali.");
      await renderBookings();
    } catch (error) { showToast(error.message, true); }
    return;
  }
  const payBooking = event.target.closest("[data-pay-booking]");
  if (payBooking) {
    const result = payBooking.dataset.payResult;
    const bookingId = payBooking.dataset.payBooking;
    const methodSelect = document.querySelector(`#pay-method-${bookingId}`);
    const paymentMethod = methodSelect ? methodSelect.value : "qris";
    if (result === "failed" && !confirm("Simulasikan pembayaran gagal? Booking akan dibatalkan dan kursi dikembalikan.")) return;
    const actionButtons = pageContent.querySelectorAll(`[data-pay-booking="${bookingId}"]`);
    actionButtons.forEach((button) => { button.disabled = true; });
    try {
      await api(`/payments/${bookingId}/simulate`, {
        method: "POST",
        body: JSON.stringify({ payment_method: paymentMethod, simulate_result: result })
      });
      if (result === "failed") {
        showToast("Pembayaran gagal. Pemesanan dibatalkan dan kursi dikembalikan.");
      } else {
        showToast("Pembayaran berhasil. E-ticket telah diterbitkan.");
      }
      await renderBookings();
    } catch (error) { showToast(error.message, true); await renderBookings(); }
    return;
  }
  const editMovie = event.target.closest("[data-edit-movie]");
  if (editMovie) {
    try {
      const movie = await api(`/movies/${editMovie.dataset.editMovie}`);
      const title = prompt("Judul film", movie.title);
      if (title === null) return;
      const genre = prompt("Genre", movie.genre);
      if (genre === null) return;
      const duration = prompt("Durasi dalam menit", movie.duration);
      if (duration === null) return;
      await api(`/movies/${movie.id}`, { method: "PUT", body: JSON.stringify({
        title: title.trim(), genre: genre.trim(), duration: Number(duration)
      })});
      showToast("Data film berhasil diperbarui.");
      await renderAdmin();
    } catch (error) { showToast(error.message, true); }
    return;
  }
  const editShowtime = event.target.closest("[data-edit-showtime]");
  if (editShowtime) {
    try {
      const showtime = await api(`/showtimes/${editShowtime.dataset.editShowtime}`);
      const price = prompt("Harga tiket baru", showtime.price);
      if (price === null) return;
      if (!Number.isFinite(Number(price)) || Number(price) <= 0) throw new Error("Harga harus lebih dari nol.");
      await api(`/showtimes/${showtime.id}`, { method: "PUT", body: JSON.stringify({
        price: Number(price)
      }) });
      showToast("Harga tiket berhasil diperbarui.");
      await renderAdmin();
    } catch (error) { showToast(error.message, true); }
    return;
  }
  const removeShowtime = event.target.closest("[data-delete-showtime]");
  if (removeShowtime && confirm("Hapus jadwal ini?")) {
    try {
      await api(`/showtimes/${removeShowtime.dataset.deleteShowtime}`, { method: "DELETE" });
      showToast("Jadwal berhasil dihapus.");
      await renderAdmin();
    } catch (error) { showToast(error.message, true); }
    return;
  }
  const remove = event.target.closest("[data-delete-movie]");
  if (remove && confirm("Hapus film ini?")) {
    try {
      await api(`/movies/${remove.dataset.deleteMovie}`, { method: "DELETE" });
      showToast("Film berhasil dihapus.");
      await renderAdmin();
    } catch (error) { showToast(error.message, true); }
  }
});

async function initialize() {
  try {
    await fetch("/health");
    $("#connection-label").textContent = "API aktif";
    $("#connection-label").classList.add("online");
  } catch {
    $("#connection-label").textContent = "API tidak tersedia";
  }
  if (!accessToken) return;
  try {
    currentUser = await api("/users/me");
    showAuthenticatedApp();
  } catch {
    logout(false);
  }
}

initialize();
