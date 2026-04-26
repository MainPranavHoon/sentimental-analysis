document.addEventListener('DOMContentLoaded', () => {
    const searchBtn = document.getElementById('search-btn');
    const movieInput = document.getElementById('movie-input');
    const loading = document.getElementById('loading');
    const movieSelection = document.getElementById('movie-selection');
    const movieList = document.getElementById('movie-list');
    const results = document.getElementById('results');
    const reviewsList = document.getElementById('reviews-list');
    const resetBtn = document.getElementById('reset-btn');

    // Search functionality
    searchBtn.addEventListener('click', performSearch);
    movieInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });

    // Reset
    resetBtn.addEventListener('click', () => {
        results.classList.add('hidden');
        document.querySelector('.search-section').classList.remove('hidden');
        movieInput.value = '';
        movieInput.focus();
    });

    async function performSearch() {
        const query = movieInput.value.trim();
        if (!query) return;

        showLoading(true);
        movieSelection.classList.add('hidden');
        results.classList.add('hidden');

        try {
            const response = await fetch(`/search?query=${encodeURIComponent(query)}`);
            const data = await response.json();

            if (data.error) {
                alert('Error: ' + data.error);
                return;
            }

            if (data.length === 0) {
                alert('No movies found!');
                return;
            }

            displayMovies(data);
        } catch (error) {
            console.error(error);
            alert('Something went wrong!');
        } finally {
            showLoading(false);
        }
    }

    function displayMovies(movies) {
        movieList.innerHTML = '';
        movies.forEach(movie => {
            const card = document.createElement('div');
            card.className = 'movie-card';
            card.innerHTML = `
                <img src="${movie.img_url || 'https://via.placeholder.com/150x225?text=No+Image'}" alt="${movie.title}">
                <h3>${movie.title}</h3>
                <p>${movie.year}</p>
            `;
            card.addEventListener('click', () => analyzeMovie(movie.imdb_id));
            movieList.appendChild(card);
        });
        movieSelection.classList.remove('hidden');
    }

    async function analyzeMovie(id) {
        movieSelection.classList.add('hidden');
        // keep search visible or hide? Let's hide to focus on results
        document.querySelector('.search-section').classList.add('hidden');

        showLoading(true);

        try {
            const response = await fetch(`/analyze?id=${id}`);
            const data = await response.json();

            if (data.error) {
                alert('Error: ' + data.error);
                document.querySelector('.search-section').classList.remove('hidden'); // Show search again
                return;
            }

            displayResults(data);
        } catch (error) {
            console.error(error);
            alert('Analysis failed!');
            document.querySelector('.search-section').classList.remove('hidden');
        } finally {
            showLoading(false);
        }
    }

    function displayResults(data) {
        // Overall Score
        const scoreRing = document.getElementById('score-ring');
        const overallScore = document.getElementById('overall-score');
        const verdict = document.getElementById('overall-verdict');

        const percentage = Math.round((data.overall_score + 1) * 50);
        overallScore.textContent = `${percentage}%`;

        scoreRing.className = 'score-ring';
        verdict.className = '';

        if (data.overall_sentiment === 'Positive') {
            scoreRing.classList.add('positive');
            verdict.style.color = 'var(--positive)';
        } else if (data.overall_sentiment === 'Negative') {
            scoreRing.classList.add('negative');
            verdict.style.color = 'var(--negative)';
        } else {
            scoreRing.classList.add('neutral');
            verdict.style.color = 'var(--neutral)';
        }

        verdict.textContent = data.overall_sentiment;

        // Reviews
        reviewsList.innerHTML = '';
        data.reviews.forEach(review => {
            const reviewCard = document.createElement('div');

            let sentimentClass = 'neutral';
            if (review.sentiment === 'positive') sentimentClass = 'positive';
            if (review.sentiment === 'negative') sentimentClass = 'negative';

            reviewCard.className = `review-card ${sentimentClass}`;

            reviewCard.innerHTML = `
                <div class="review-header">
                    <span class="review-rating"><i class="fas fa-star"></i> ${review.rating}</span>
                    <h3 class="review-title">${review.title}</h3>
                </div>
                <div class="review-content">
                    ${review.text}
                </div>
                <div class="review-footer">
                    <div class="actions">
                        <span><i class="far fa-thumbs-up"></i> Helpful</span>
                        <span><i class="far fa-thumbs-down"></i></span>
                    </div>
                </div>
            `;

            reviewsList.appendChild(reviewCard);
        });

        results.classList.remove('hidden');
    }

    function showLoading(show) {
        if (show) loading.classList.remove('hidden');
        else loading.classList.add('hidden');
    }
});
