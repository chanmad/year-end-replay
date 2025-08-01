import json
from datetime import datetime
from collections import Counter, defaultdict
import re
import logging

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


def process_twitter_data(data):
    """
    Process Twitter/X data export to generate year-end statistics
    Expected format: Twitter data export JSON
    """
    stats = {}
    
    # Handle different possible data structures
    tweets = []
    if isinstance(data, list):
        tweets = data
    elif isinstance(data, dict):
        # Try different possible keys from Twitter export
        tweets = data.get('tweets', data.get('tweet', data.get('data', [])))
        
        # Twitter export often has nested structure
        if not tweets and 'window' in data:
            window_data = data['window']
            if 'YTD' in window_data:
                ytd_data = window_data['YTD']
                tweets = ytd_data.get('tweets', ytd_data.get('tweet', []))
    
    if not tweets:
        return {"error": "No tweets found in the uploaded data"}
    
    # Filter for 2024 data
    current_year_tweets = []
    total_tweets = len(tweets)
    
    for tweet in tweets:
        timestamp = tweet.get('created_at', tweet.get('timestamp', ''))
        if timestamp:
            try:
                # Parse Twitter timestamp format
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    # Try common formats
                    for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%a %b %d %H:%M:%S %z %Y']:
                        try:
                            dt = datetime.strptime(timestamp, fmt)
                            break
                        except:
                            continue
                    else:
                        continue
                
                if dt.year == 2024:
                    current_year_tweets.append(tweet)
            except:
                continue
    
    if not current_year_tweets:
        # If no 2024 data, use recent data for demo
        current_year_tweets = tweets[-100:] if len(tweets) > 100 else tweets
    
    # Basic statistics
    stats['total_tweets'] = len(current_year_tweets)
    stats['total_tweets_all_time'] = total_tweets
    
    # Text analysis
    all_text = []
    hashtags = []
    mentions = []
    retweets = 0
    replies = 0
    likes_given = 0
    
    for tweet in current_year_tweets:
        text = tweet.get('full_text', tweet.get('text', ''))
        if text:
            all_text.append(text)
            
            # Extract hashtags and mentions
            hashtags.extend(re.findall(r'#(\w+)', text))
            mentions.extend(re.findall(r'@(\w+)', text))
            
            # Count tweet types
            if text.startswith('RT @'):
                retweets += 1
            elif tweet.get('in_reply_to_user_id') or text.startswith('@'):
                replies += 1
        
        # Count engagement
        likes_given += tweet.get('favorite_count', 0)
    
    # Most used words (excluding common words and URLs)
    common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'rt', 'https', 'http', 'www', 'com'}
    
    all_words = []
    for text in all_text:
        # Remove URLs and clean text
        clean_text = re.sub(r'http\S+|www\S+', '', text.lower())
        clean_text = re.sub(r'[^a-zA-Z\s]', '', clean_text)
        words = [word for word in clean_text.split() if len(word) > 2 and word not in common_words]
        all_words.extend(words)
    
    # Calculate statistics
    stats['original_tweets'] = len(current_year_tweets) - retweets - replies
    stats['retweets'] = retweets
    stats['replies'] = replies
    stats['total_likes_given'] = likes_given
    
    # Top hashtags
    hashtag_counts = Counter(hashtags)
    stats['top_hashtags'] = [{'hashtag': tag, 'count': count} for tag, count in hashtag_counts.most_common(10)]
    
    # Top mentions
    mention_counts = Counter(mentions)
    stats['top_mentions'] = [{'mention': mention, 'count': count} for mention, count in mention_counts.most_common(10)]
    
    # Most used words
    word_counts = Counter(all_words)
    stats['top_words'] = [{'word': word, 'count': count} for word, count in word_counts.most_common(20)]
    
    # Monthly activity
    monthly_tweets = defaultdict(int)
    for tweet in current_year_tweets:
        timestamp = tweet.get('created_at', tweet.get('timestamp', ''))
        if timestamp:
            try:
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%a %b %d %H:%M:%S %z %Y']:
                        try:
                            dt = datetime.strptime(timestamp, fmt)
                            break
                        except:
                            continue
                    else:
                        continue
                
                month_key = f"{dt.year}-{dt.month:02d}"
                monthly_tweets[month_key] += 1
            except:
                continue
    
    stats['monthly_activity'] = [{'month': month, 'count': count} for month, count in sorted(monthly_tweets.items())]
    
    # Engagement insights
    if current_year_tweets:
        avg_likes = likes_given / len(current_year_tweets)
        stats['average_likes_per_tweet'] = round(avg_likes, 2)
        
        tweet_types = {
            'Original Tweets': stats['original_tweets'],
            'Retweets': retweets,
            'Replies': replies
        }
        stats['tweet_type_breakdown'] = [{'type': k, 'count': v} for k, v in tweet_types.items()]
    
    stats['data_type'] = 'twitter'
    return stats


def process_reddit_data(data):
    """
    Process Reddit data export to generate year-end statistics
    Expected format: Reddit data export JSON
    """
    stats = {}
    
    # Handle different possible data structures
    posts = []
    comments = []
    
    if isinstance(data, dict):
        # Reddit export structure
        posts = data.get('posts', data.get('submissions', []))
        comments = data.get('comments', [])
        
        # Sometimes data is nested differently
        if not posts and not comments:
            for key, value in data.items():
                if isinstance(value, list) and value:
                    # Check if it looks like posts (has title/body)
                    if any('title' in item or 'body' in item for item in value[:5] if isinstance(item, dict)):
                        if 'title' in str(value[0]):
                            posts.extend(value)
                        else:
                            comments.extend(value)
    elif isinstance(data, list):
        # If it's just a list, try to determine type
        if data and isinstance(data[0], dict):
            if 'title' in data[0] or 'selftext' in data[0]:
                posts = data
            else:
                comments = data
    
    if not posts and not comments:
        return {"error": "No Reddit posts or comments found in the uploaded data"}
    
    # Filter for 2024 data
    current_year_posts = []
    current_year_comments = []
    
    for post in posts:
        timestamp = post.get('created_utc', post.get('created', ''))
        if timestamp:
            try:
                # Reddit timestamps are usually UTC seconds
                if isinstance(timestamp, (int, float)):
                    dt = datetime.fromtimestamp(timestamp)
                else:
                    dt = datetime.fromisoformat(str(timestamp).replace('Z', '+00:00'))
                
                if dt.year == 2024:
                    current_year_posts.append(post)
            except:
                continue
    
    for comment in comments:
        timestamp = comment.get('created_utc', comment.get('created', ''))
        if timestamp:
            try:
                if isinstance(timestamp, (int, float)):
                    dt = datetime.fromtimestamp(timestamp)
                else:
                    dt = datetime.fromisoformat(str(timestamp).replace('Z', '+00:00'))
                
                if dt.year == 2024:
                    current_year_comments.append(comment)
            except:
                continue
    
    # If no 2024 data, use recent data for demo
    if not current_year_posts and not current_year_comments:
        current_year_posts = posts[-50:] if len(posts) > 50 else posts
        current_year_comments = comments[-100:] if len(comments) > 100 else comments
    
    # Basic statistics
    stats['total_posts'] = len(current_year_posts)
    stats['total_comments'] = len(current_year_comments)
    stats['total_posts_all_time'] = len(posts)
    stats['total_comments_all_time'] = len(comments)
    
    # Subreddit analysis
    subreddits = []
    post_karma = 0
    comment_karma = 0
    
    for post in current_year_posts:
        subreddit = post.get('subreddit', '')
        if subreddit:
            subreddits.append(subreddit)
        post_karma += post.get('score', post.get('ups', 0))
    
    for comment in current_year_comments:
        subreddit = comment.get('subreddit', '')
        if subreddit:
            subreddits.append(subreddit)
        comment_karma += comment.get('score', comment.get('ups', 0))
    
    # Top subreddits
    subreddit_counts = Counter(subreddits)
    stats['top_subreddits'] = [{'subreddit': sub, 'count': count} for sub, count in subreddit_counts.most_common(10)]
    
    # Karma statistics
    stats['total_post_karma'] = post_karma
    stats['total_comment_karma'] = comment_karma
    stats['total_karma'] = post_karma + comment_karma
    
    # Text analysis for posts and comments
    all_text = []
    
    for post in current_year_posts:
        title = post.get('title', '')
        body = post.get('selftext', post.get('body', ''))
        if title:
            all_text.append(title)
        if body:
            all_text.append(body)
    
    for comment in current_year_comments:
        body = comment.get('body', '')
        if body and body != '[deleted]' and body != '[removed]':
            all_text.append(body)
    
    # Most used words
    common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'reddit', 'post', 'comment', 'subreddit'}
    
    all_words = []
    for text in all_text:
        # Clean text
        clean_text = re.sub(r'http\S+|www\S+', '', text.lower())
        clean_text = re.sub(r'[^a-zA-Z\s]', '', clean_text)
        words = [word for word in clean_text.split() if len(word) > 2 and word not in common_words]
        all_words.extend(words)
    
    # Most used words
    word_counts = Counter(all_words)
    stats['top_words'] = [{'word': word, 'count': count} for word, count in word_counts.most_common(20)]
    
    # Monthly activity
    monthly_activity = defaultdict(lambda: {'posts': 0, 'comments': 0})
    
    for post in current_year_posts:
        timestamp = post.get('created_utc', post.get('created', ''))
        if timestamp:
            try:
                if isinstance(timestamp, (int, float)):
                    dt = datetime.fromtimestamp(timestamp)
                else:
                    dt = datetime.fromisoformat(str(timestamp).replace('Z', '+00:00'))
                
                month_key = f"{dt.year}-{dt.month:02d}"
                monthly_activity[month_key]['posts'] += 1
            except:
                continue
    
    for comment in current_year_comments:
        timestamp = comment.get('created_utc', comment.get('created', ''))
        if timestamp:
            try:
                if isinstance(timestamp, (int, float)):
                    dt = datetime.fromtimestamp(timestamp)
                else:
                    dt = datetime.fromisoformat(str(timestamp).replace('Z', '+00:00'))
                
                month_key = f"{dt.year}-{dt.month:02d}"
                monthly_activity[month_key]['comments'] += 1
            except:
                continue
    
    stats['monthly_activity'] = [
        {
            'month': month, 
            'posts': data['posts'], 
            'comments': data['comments'],
            'total': data['posts'] + data['comments']
        } 
        for month, data in sorted(monthly_activity.items())
    ]
    
    # Activity insights
    if current_year_posts or current_year_comments:
        stats['activity_breakdown'] = [
            {'type': 'Posts', 'count': len(current_year_posts)},
            {'type': 'Comments', 'count': len(current_year_comments)}
        ]
        
        if current_year_posts:
            avg_post_karma = post_karma / len(current_year_posts)
            stats['average_post_karma'] = round(avg_post_karma, 2)
        
        if current_year_comments:
            avg_comment_karma = comment_karma / len(current_year_comments)
            stats['average_comment_karma'] = round(avg_comment_karma, 2)
    
    stats['data_type'] = 'reddit'
    return stats
