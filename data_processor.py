import json
from datetime import datetime
from collections import Counter, defaultdict
import re

def process_youtube_data(data):
    """
    Process YouTube takeout data to generate year-end statistics
    Expected format: YouTube takeout JSON with watch history
    """
    stats = {}
    
    # Handle different possible data structures
    if isinstance(data, list):
        watch_history = data
    elif isinstance(data, dict):
        # Try different possible keys
        watch_history = data.get('watch_history', data.get('history', data.get('items', [])))
    else:
        return {"error": "Invalid data format"}
    
    if not watch_history:
        return {"error": "No watch history found in the uploaded data"}
    
    # Filter for 2024 data
    current_year_data = []
    total_videos = len(watch_history)
    
    for item in watch_history:
        # Handle different timestamp formats
        timestamp = None
        if 'time' in item:
            timestamp = item['time']
        elif 'timestamp' in item:
            timestamp = item['timestamp']
        elif 'date' in item:
            timestamp = item['date']
        
        if timestamp:
            try:
                # Parse various timestamp formats
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                
                if dt.year == 2024:
                    current_year_data.append(item)
            except:
                continue
    
    if not current_year_data:
        # If no 2024 data, use all data for demo purposes
        current_year_data = watch_history[-100:] if len(watch_history) > 100 else watch_history
    
    # Basic statistics
    stats['total_videos_watched'] = len(current_year_data)
    stats['total_videos_all_time'] = total_videos
    
    # Extract video titles and channels
    video_titles = []
    channels = []
    categories = []
    
    for item in current_year_data:
        # Handle different possible field names
        title = item.get('title', item.get('titleUrl', item.get('name', 'Unknown Video')))
        if title and title != 'Unknown Video':
            video_titles.append(title)
        
        # Extract channel from title or separate field
        channel = item.get('subtitles', item.get('channel', ''))
        if isinstance(channel, list) and channel:
            channel = channel[0].get('name', '') if isinstance(channel[0], dict) else str(channel[0])
        elif isinstance(channel, dict):
            channel = channel.get('name', '')
        
        if channel:
            channels.append(channel)
    
    # Top channels
    if channels:
        channel_counts = Counter(channels)
        stats['top_channels'] = dict(channel_counts.most_common(10))
        stats['top_channel'] = channel_counts.most_common(1)[0][0] if channel_counts else "N/A"
        stats['top_channel_count'] = channel_counts.most_common(1)[0][1] if channel_counts else 0
    else:
        stats['top_channels'] = {}
        stats['top_channel'] = "N/A"
        stats['top_channel_count'] = 0
    
    # Estimate watch time (assume average 8 minutes per video)
    estimated_watch_time = len(current_year_data) * 8 / 60  # hours
    stats['total_watch_time'] = round(estimated_watch_time, 1)
    
    # Monthly breakdown
    monthly_views = defaultdict(int)
    for item in current_year_data:
        timestamp = item.get('time', item.get('timestamp', item.get('date', '')))
        if timestamp:
            try:
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                month_key = f"{dt.year}-{dt.month:02d}"
                monthly_views[month_key] += 1
            except:
                continue
    
    stats['monthly_breakdown'] = dict(monthly_views)
    
    # Most active month
    if monthly_views:
        most_active_month = max(monthly_views.items(), key=lambda x: x[1])
        month_num = int(most_active_month[0].split('-')[1])
        month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        stats['most_active_month'] = month_names[month_num]
        stats['most_active_month_count'] = most_active_month[1]
    else:
        stats['most_active_month'] = "N/A"
        stats['most_active_month_count'] = 0
    
    # Generate insights
    insights = []
    if estimated_watch_time > 100:
        insights.append(f"You spent over {int(estimated_watch_time)} hours watching videos this year!")
    if stats['top_channel_count'] > 10:
        insights.append(f"You're a big fan of {stats['top_channel']} - you watched {stats['top_channel_count']} of their videos!")
    if len(stats['top_channels']) > 50:
        insights.append("You have diverse viewing habits - you watched videos from over 50 different channels!")
    
    stats['insights'] = insights
    stats['data_type'] = 'youtube'
    
    return stats

def process_yelp_data(data):
    """
    Process Yelp data to generate year-end statistics
    Expected format: Yelp data export JSON
    """
    stats = {}
    
    # Handle different possible data structures
    if isinstance(data, list):
        reviews = data
    elif isinstance(data, dict):
        reviews = data.get('reviews', data.get('data', data.get('items', [])))
    else:
        return {"error": "Invalid data format"}
    
    if not reviews:
        return {"error": "No reviews found in the uploaded data"}
    
    # Filter for 2024 data
    current_year_reviews = []
    total_reviews = len(reviews)
    
    for review in reviews:
        date_str = review.get('date', review.get('review_date', review.get('created_date', '')))
        if date_str:
            try:
                if isinstance(date_str, str):
                    # Try different date formats
                    for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S']:
                        try:
                            dt = datetime.strptime(date_str, fmt)
                            break
                        except:
                            continue
                    else:
                        continue
                else:
                    continue
                
                if dt.year == 2024:
                    current_year_reviews.append(review)
            except:
                continue
    
    if not current_year_reviews:
        # If no 2024 data, use recent data for demo
        current_year_reviews = reviews[-50:] if len(reviews) > 50 else reviews
    
    # Basic statistics
    stats['total_reviews_written'] = len(current_year_reviews)
    stats['total_reviews_all_time'] = total_reviews
    
    # Rating distribution
    ratings = []
    business_names = []
    categories = []
    
    for review in current_year_reviews:
        rating = review.get('rating', review.get('stars', review.get('star_rating', 0)))
        if rating:
            ratings.append(int(rating) if isinstance(rating, (int, float)) else 0)
        
        business = review.get('business_name', review.get('name', review.get('business', '')))
        if business:
            business_names.append(business)
        
        category = review.get('categories', review.get('category', ''))
        if category:
            if isinstance(category, list):
                categories.extend(category)
            else:
                categories.append(category)
    
    # Rating statistics
    if ratings:
        stats['average_rating'] = round(sum(ratings) / len(ratings), 1)
        rating_counts = Counter(ratings)
        stats['rating_distribution'] = dict(rating_counts)
        stats['most_common_rating'] = rating_counts.most_common(1)[0][0]
    else:
        stats['average_rating'] = 0
        stats['rating_distribution'] = {}
        stats['most_common_rating'] = 0
    
    # Top businesses reviewed
    if business_names:
        business_counts = Counter(business_names)
        stats['top_businesses'] = dict(business_counts.most_common(10))
        stats['favorite_business'] = business_counts.most_common(1)[0][0] if business_counts else "N/A"
        stats['favorite_business_reviews'] = business_counts.most_common(1)[0][1] if business_counts else 0
    else:
        stats['top_businesses'] = {}
        stats['favorite_business'] = "N/A"
        stats['favorite_business_reviews'] = 0
    
    # Category analysis
    if categories:
        category_counts = Counter(categories)
        stats['top_categories'] = dict(category_counts.most_common(10))
        stats['favorite_category'] = category_counts.most_common(1)[0][0] if category_counts else "N/A"
    else:
        stats['top_categories'] = {}
        stats['favorite_category'] = "N/A"
    
    # Monthly breakdown
    monthly_reviews = defaultdict(int)
    for review in current_year_reviews:
        date_str = review.get('date', review.get('review_date', review.get('created_date', '')))
        if date_str:
            try:
                dt = None
                for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S']:
                    try:
                        dt = datetime.strptime(date_str, fmt)
                        break
                    except:
                        continue
                if dt:
                    month_key = f"{dt.year}-{dt.month:02d}"
                    monthly_reviews[month_key] += 1
            except:
                continue
    
    stats['monthly_breakdown'] = dict(monthly_reviews)
    
    # Most active month
    if monthly_reviews:
        most_active_month = max(monthly_reviews.items(), key=lambda x: x[1])
        month_num = int(most_active_month[0].split('-')[1])
        month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        stats['most_active_reviewing_month'] = month_names[month_num]
        stats['most_active_reviewing_month_count'] = most_active_month[1]
    else:
        stats['most_active_reviewing_month'] = "N/A"
        stats['most_active_reviewing_month_count'] = 0
    
    # Generate insights
    insights = []
    if stats['total_reviews_written'] > 20:
        insights.append(f"You're an active reviewer! You wrote {stats['total_reviews_written']} reviews this year.")
    if stats['average_rating'] > 4:
        insights.append("You're quite generous with your ratings - you tend to find the good in places!")
    elif stats['average_rating'] < 3:
        insights.append("You have high standards - you're selective about what deserves high ratings!")
    if stats['favorite_business_reviews'] > 3:
        insights.append(f"You really love {stats['favorite_business']} - you reviewed them {stats['favorite_business_reviews']} times!")
    
    stats['insights'] = insights
    stats['data_type'] = 'yelp'
    
    return stats
