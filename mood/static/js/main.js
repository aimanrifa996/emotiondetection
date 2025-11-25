document.addEventListener('DOMContentLoaded', () => {
    const recommendBtn = document.getElementById('recommend-btn');
    const loader = document.getElementById('loader');
    const btnText = document.querySelector('.btn-text');
    const resultsSection = document.getElementById('results-section');
    const detectedEmotionSpan = document.getElementById('detected-emotion');
    const videoGrid = document.getElementById('video-grid');
    const languageSelect = document.getElementById('language-select');

    recommendBtn.addEventListener('click', async () => {
        // UI Loading State
        recommendBtn.disabled = true;
        loader.style.display = 'block';
        btnText.textContent = 'Analyzing...';
        resultsSection.classList.add('hidden');

        try {
            // Get selected language
            const language = languageSelect.value;

            const response = await fetch(`/get_recommendation?language=${language}`);
            const data = await response.json();

            if (data.error) {
                alert('Error: ' + data.error);
                return;
            }

            // Update UI with results
            detectedEmotionSpan.textContent = data.emotion;
            renderVideos(data.videos);
            resultsSection.classList.remove('hidden');

            // Scroll to results
            resultsSection.scrollIntoView({ behavior: 'smooth' });

        } catch (error) {
            console.error('Error fetching recommendations:', error);
            alert('Failed to get recommendations. Please try again.');
        } finally {
            // Reset Button State
            recommendBtn.disabled = false;
            loader.style.display = 'none';
            btnText.textContent = 'Get Recommendations';
        }
    });

    function renderVideos(videos) {
        videoGrid.innerHTML = '';

        if (videos.length === 0) {
            videoGrid.innerHTML = '<p class="no-results">No videos found.</p>';
            return;
        }

        videos.forEach(video => {
            const card = document.createElement('div');
            card.className = 'video-card';
            card.onclick = () => window.open(`https://www.youtube.com/watch?v=${video.videoId}`, '_blank');

            card.innerHTML = `
                <div class="thumbnail-wrapper">
                    <img src="${video.thumbnail}" alt="${video.title}">
                </div>
                <div class="card-content">
                    <h3 class="video-title">${video.title}</h3>
                    <p class="channel-name">${video.channel}</p>
                </div>
            `;
            videoGrid.appendChild(card);
        });
    }
});
