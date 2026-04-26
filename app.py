from flask import Flask, render_template, request, jsonify
from bs4 import BeautifulSoup
import requests
import re
import random
import pickle
import os

app = Flask(__name__)

# Load Custom Model
MODEL_PATH = 'sentiment_model.pkl'
print(f"Loading custom model from {MODEL_PATH}...")
try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'TE': 'Trailers'
}

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    return text

def get_mock_reviews(movie_id):
    """Fallback mock reviews with titles and ratings."""
    reviews = [
        {
            "title": "A Cinematic Masterpiece",
            "rating": "10/10",
            "text": "This movie was absolutely mind-blowing! The visual effects were stunning and the story kept me on the edge of my seat. I've never seen anything like it. The way the director played with time and space was ingenious. Highly recommended for anyone who loves sci-fi and thrills."
        },
        {
            "title": "Confusing but beautiful",
            "rating": "6/10",
            "text": "I didn't really get the plot. It was too confusing for me. However, I can't deny that it looked amazing. The cinematography was top-notch, but I felt lost half the time. Maybe I need to watch it again to understand the nuances."
        },
        {
            "title": "Nolan at his best",
            "rating": "9/10",
            "text": "A masterpiece of modern cinema. Nolan does it again. The cast delivered incredible performances, especially the lead. The soundtrack by Hans Zimmer is legendary and adds so much depth to every scene. Truly an experience."
        },
        {
            "title": "Too much hype",
            "rating": "4/10",
            "text": "Overrated. I fell asleep halfway through. People act like this is the deepest movie ever, but it felt like a gimmick. I prefer stories with more heart and less puzzle-solving. Just not my cup of tea."
        },
        {
            "title": "A visual treat",
            "rating": "8/10",
            "text": "Visuals: 10/10. Story: 8/10. Pacing: 6/10. It drags a bit in the middle, but the climax is worth it. I would recommend seeing it on the biggest screen possible."
        }
    ]
    return reviews

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/search', methods=['GET'])
def search_movie():
    query = request.args.get('query')
    if not query:
        return jsonify({'error': 'No query provided'}), 400

    url = f"https://www.imdb.com/find?q={query}&s=tt&ttype=ft&ref_=fn_ft"
    
    try:
        response = requests.get(url, headers=HEADERS)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        results = []
        items = soup.find_all('li', class_='ipc-metadata-list-summary-item')
        
        for item in items[:6]:
            try:
                title_tag = item.find('a', class_='ipc-metadata-list-summary-item__t')
                if not title_tag:
                     title_tag = item.find('a', href=lambda x: x and x.startswith('/title/'))
                
                if not title_tag: continue

                title = title_tag.text
                link = title_tag['href']
                
                match = re.search(r'(tt\d+)', link)
                if not match: continue
                movie_id = match.group(1)

                year_tag = item.find('span', class_='ipc-metadata-list-summary-item__li')
                year = year_tag.text if year_tag else "N/A"
                
                img_tag = item.find('img')
                # Try to get image src
                img_url = "https://via.placeholder.com/150x225?text=No+Image"
                if img_tag:
                     if 'src' in img_tag.attrs: img_url = img_tag['src']
                     elif 'srcset' in img_tag.attrs: img_url = img_tag['srcset'].split(',')[0].split(' ')[0]

                if "nopicture" in img_url:
                    img_url = "https://via.placeholder.com/150x225?text=No+Image"

                results.append({
                    'title': title,
                    'year': year,
                    'imdb_id': movie_id,
                    'img_url': img_url
                })
            except Exception:
                continue
                
        return jsonify(results)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['GET'])
def analyze_reviews():
    movie_id = request.args.get('id')
    if not movie_id:
        return jsonify({'error': 'No content ID provided'}), 400

    url = f"https://www.imdb.com/title/{movie_id}/reviews?sort=helpfulnessScore&dir=desc&ratingFilter=0"
    
    reviews_data = []
    source = "Live IMDb"
    error_message = None


    try:
        req_headers = HEADERS.copy()
        req_headers['Referer'] = f"https://www.imdb.com/title/{movie_id}/"
        
        response = requests.get(url, headers=req_headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # New Layout Selector - Regex to match 'review-card' or 'review-card-parent'
        review_containers = soup.find_all('div', attrs={'data-testid': re.compile(r'review-card')})
        
        if not review_containers:
            # Fallback to old layout just in case
            review_containers = soup.find_all('div', class_='lister-item-content')

        if review_containers:
            for item in review_containers[:25]:
                try:
                    # Initialize fields
                    title_text = "Review"
                    rating_text = "N/A"
                    text_content = ""

                    # Check which layout we have by checking for specific new-layout attributes
                    if item.has_attr('data-testid'):
                        # --- New Layout ---
                        
                        # Title: usually in an H3
                        title_elem = item.find('h3')
                        if title_elem:
                            title_text = title_elem.text.strip()
                        
                        # Rating: usually in aria-label of a span
                        rating_elem = item.find('span', attrs={'aria-label': True})
                        if rating_elem and 'rating' in rating_elem['aria-label'].lower():
                            # Extract number after "rating" 
                            # Example: "Didako1221's rating: 10"
                            match = re.search(r'rating\D+(\d+)', rating_elem['aria-label'], re.IGNORECASE)
                            if match:
                                rating_text = f"{match.group(1)}/10"

                        
                        # Body: .ipc-html-content-inner-div
                        body_elem = item.select_one('.ipc-html-content-inner-div')
                        if body_elem:
                            text_content = body_elem.text.strip()

                    else:
                        # --- Old Layout (lister-item-content) ---
                        
                        # Title
                        title = item.find('a', class_='title')
                        if title: title_text = title.text.strip()
                        
                        # Rating
                        rating_span = item.find('span', class_='rating-other-user-rating')
                        if rating_span:
                            val = rating_span.find('span')
                            if val: rating_text = f"{val.text}/10"
                        
                        # Text
                        content_div = item.find('div', class_='text')
                        if content_div: text_content = content_div.text.strip()

                    # Only add if we found text
                    if text_content:
                        reviews_data.append({
                            'title': title_text,
                            'rating': rating_text,
                            'text': text_content
                        })
                except Exception as e:
                    print(f"Error parsing review item: {e}")
                    continue
        else:
            print("No reviews found via scraping. Switching to mock data.")
            reviews_data = get_mock_reviews(movie_id)
            source = "Mock Data (IMDb Blocked)"

    except Exception as e:
        print(f"Review fetch error: {e}. Switching to mock data.")
        reviews_data = get_mock_reviews(movie_id)
        source = "Mock Data (Error)"
        error_message = str(e)


    analyzed_reviews = []
    positive_count = 0
    total_analyzed = 0
    
    for review in reviews_data:
        text = review['text']
        cleaned = clean_text(text)
        
        score = 0
        sentiment = 'neutral'
        
        if model:
            prediction = model.predict([cleaned])[0]
            probs = model.predict_proba([cleaned])[0]
            pos_index = list(model.classes_).index('positive')
            pos_prob = probs[pos_index]
            score = (pos_prob * 2) - 1
            sentiment = prediction
        else:
            score = random.uniform(-1, 1)
            sentiment = 'positive' if score > 0 else 'negative'

        analyzed_reviews.append({
            'title': review.get('title', 'Review'),
            'rating': review.get('rating', 'N/A'),
            'text': text,
            'score': float(score),
            'sentiment': sentiment
        })
        
        if sentiment == 'positive':
            positive_count += 1
        total_analyzed += 1
    
    if not analyzed_reviews:
         return jsonify({'error': 'No valid reviews could be analyzed'}), 404

    if total_analyzed > 0:
        positive_ratio = positive_count / total_analyzed
        avg_score = (positive_ratio * 2) - 1 
        
        if positive_ratio > 0.6: overall_sentiment = "Positive"
        elif positive_ratio < 0.4: overall_sentiment = "Negative"
        else: overall_sentiment = "Mixed"
    else:
        avg_score = 0
        overall_sentiment = "Neutral"

    return jsonify({
        'reviews': analyzed_reviews,
        'overall_score': avg_score,
        'overall_sentiment': overall_sentiment,
        'source': source,
        'model': 'Custom Model',
        'debug_error': error_message
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
