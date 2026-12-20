
const movieContainer = document.getElementById("movie-list");
const loadingElement = document.getElementById("loading-message");

async function loadMovies() {
    loadingElement.textContent = "Sedang memuat daftar film...";
    movieContainer.innerHTML = "";

    try {
        const response = await fetch("/movies/");

        if (!response.ok) {
            throw new Error("Gagal mengambil data film dari server.");
        }

        const movies = await response.json();

        loadingElement.textContent = "";

        if (movies.length === 0) {
            loadingElement.textContent = "Belum ada film yang tersedia.";
            return;
        }

        movies.forEach((movie) => {
            const card = document.createElement("article");
            card.className = "movie-card";

            const title = document.createElement("h2");
            title.textContent = movie.title;

            const genre = document.createElement("p");
            genre.textContent = `Genre: ${movie.genre}`;

            const duration = document.createElement("p");
            duration.textContent = `Durasi: ${movie.duration} menit`;

            const status = document.createElement("p");
            status.textContent = `Status: ${movie.status}`;

            card.append(title, genre, duration, status);

            if (movie.description) {
                const description = document.createElement("p");
                description.textContent = movie.description;
                card.appendChild(description);
            }

            movieContainer.appendChild(card);
        });

    } catch (error) {
        loadingElement.textContent =
            "Terjadi kesalahan: " + error.message;
    }
}

loadMovies();
