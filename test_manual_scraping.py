import requests
from bs4 import BeautifulSoup
import time
import random

def test_manual_scraping():
    movie_id = 'tt1375666' # Inception
    url = f"https://www.imdb.com/title/{movie_id}/reviews?sort=helpfulnessScore&dir=desc&ratingFilter=0"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': f'https://www.imdb.com/title/{movie_id}/',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'TE': 'Trailers'
    }

    print(f"Fetching reviews for {movie_id}...")
    try:
        response = requests.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print("Failed to fetch page.")
            return

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Original logic check
        lister_items = soup.find_all('div', class_='lister-item-content')
        print(f"Found {len(lister_items)} lister-item-content elements.")
        
        # New layout check
        review_containers = soup.find_all('div', attrs={'data-testid': 'review-card'})
        if not review_containers:
            # Fallback for "ipc" classes if new design
            review_containers = soup.select('div[class*="ipc-list-card"]')

        print(f"Found {len(review_containers)} new layout elements.")

        if review_containers:
            item = review_containers[0]
            print("\n--- First Item Analysis ---")
            print(f"Full Text Content: {item.text[:200]}...")
            
            # Try to find title
            title_elem = item.find('h3')
            print(f"H3 Content: {title_elem.text if title_elem else 'None'}")
            
            # Try to find rating - usually has aria-label or specific span
            rating_elem = item.find('span', attrs={'aria-label': True})
            print(f"Rating Aria-Label: {rating_elem['aria-label'] if rating_elem else 'None'}")
            
            # Try to find body - dump all divs
            divs = item.find_all('div')
            print("Div classes found:")
            for d in divs:
                if d.get('class'):
                    print(f"- {d.get('class')}")
                    # Check text length
                    if len(d.text) > 50:
                        print(f"  -> Potential text: {d.text[:50]}...")





    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_manual_scraping()
