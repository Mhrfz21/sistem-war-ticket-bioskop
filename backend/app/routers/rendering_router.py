
from html import escape
from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse, HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.movie_repository import MovieRepository
from app.services.movie_service import MovieService


router = APIRouter(tags=["Rendering CSR dan SSR"])

FRONTEND_SOURCE = Path(__file__).resolve().parents[3] / "frontend" / "src"


@router.get("/app", response_class=HTMLResponse)
def application_page():
    html_file = FRONTEND_SOURCE / "index.html"
    return FileResponse(
        path=html_file,
        media_type="text/html",
        headers={"Cache-Control": "no-cache"}
    )


def get_service(db: Session = Depends(get_db)):
    repository = MovieRepository(db)
    return MovieService(repository)


def render_movie_cards(movies):
    if not movies:
        return "<p>Belum ada film yang tersedia.</p>"

    cards = []

    for movie in movies:
        title = escape(str(movie.title))
        genre = escape(str(movie.genre))
        duration = escape(str(movie.duration))
        status = escape(str(movie.status))
        description = escape(str(movie.description or ""))

        cards.append(f"""
            <article class="movie-card">
                <h2>{title}</h2>
                <p>Genre: {genre}</p>
                <p>Durasi: {duration} menit</p>
                <p>Status: {status}</p>
                <p>{description}</p>
            </article>
        """)

    return "\n".join(cards)


def page_template(content, script=""):
    return f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta name="description" content="Informasi film dan jadwal tayang pada Sistem War Ticket Bioskop.">
        <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
        <title>Sistem War Ticket Bioskop</title>
        <link rel="stylesheet" href="/assets/styles.css">
    </head>
    <body>
        <main class="container">
            <h1>Sistem War Ticket Bioskop</h1>
            {content}
        </main>
        {script}
    </body>
    </html>
    """


@router.get("/csr", response_class=HTMLResponse)
def client_side_rendering():
    content = """
        <h2>Daftar Film - Client-Side Rendering</h2>
        <p>Data film diambil menggunakan JavaScript melalui API.</p>
        <p id="loading-message" class="loading">
            Menyiapkan halaman...
        </p>
        <section id="movie-list" class="movie-list"></section>
    """

    script = '<script src="/assets/csr.js" defer></script>'

    return HTMLResponse(
        content=page_template(content, script)
    )


@router.get("/ssr", response_class=HTMLResponse)
def server_side_rendering(
    service: MovieService = Depends(get_service)
):
    movies = service.get_movies()

    content = """
        <h2>Daftar Film - Server-Side Rendering</h2>
        <p>Data film sudah disiapkan oleh server sebelum HTML dikirim.</p>
        <section class="movie-list">
    """

    content += render_movie_cards(movies)
    content += "</section>"

    return HTMLResponse(
        content=page_template(content)
    )
