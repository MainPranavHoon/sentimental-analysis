from imdb import Cinemagoer

def test_cinemagoer_reviews():
    ia = Cinemagoer()
    
    # Search for "Inception"
    print("Fetching 'Inception' (ID: 1375666)...")
    try:
        movie = ia.get_movie('1375666')
        print(f"Found: {movie['title']}")
    except Exception as e:
        print(f"Error getting movie: {e}")
        return

    # Get reviews
    print("Fetching reviews...")
    try:
        # 'reviews' info set checks for user reviews
        movie_reviews = ia.get_movie_reviews(movie.movieID)
        
        reviews_data = movie_reviews.get('data', {}).get('reviews', [])
        
        if not reviews_data:
             print("No reviews found in data.")
             return

        print(f"Found {len(reviews_data)} reviews.")
        
        for i, review in enumerate(reviews_data[:3]):
            print(f"\nReview {i+1}:")
            print(f"Title: {review.get('title')}")
            print(f"Rating: {review.get('rating')}")
            print(f"Content: {review.get('content')[:100]}...") # First 100 chars
            
    except Exception as e:
        print(f"Error fetching reviews: {e}")

if __name__ == "__main__":
    test_cinemagoer_reviews()
