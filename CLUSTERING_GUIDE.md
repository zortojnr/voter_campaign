# Voter Clustering & Campaign Strategy Guide

## Overview
This guide explains the enhanced KMeans clustering system for voter segmentation and automated campaign strategy assignment in the AI Voter Intelligence Engine.

## 🎯 Key Features Implemented

### ✅ Configurable KMeans Cluster Count
- **Auto-optimization**: Uses silhouette score analysis to find optimal K (2-8 clusters)
- **Manual override**: Can specify exact number of clusters
- **Elbow method**: Analyzes inertia and silhouette scores for cluster validation

### ✅ Multi-dimensional Feature Analysis
The system analyzes voters across 6 key dimensions:
1. **Sentiment** (-1 to 1): Emotional tone toward candidate
2. **Persuasion Score** (0-100): Likelihood of vote conversion
3. **Interest Level** (1-4): Engagement level (opposition to core supporter)
4. **Message Length**: Engagement depth indicator
5. **Economy Interest** (0/1): Focus on economic issues
6. **Security Interest** (0/1): Focus on security issues

### ✅ Centroid Analysis & Interpretation
- **Feature scaling**: StandardScaler for normalized clustering
- **Centroid interpretation**: Automatic analysis of cluster characteristics
- **Strategy mapping**: Rule-based assignment of campaign strategies

## 🏷️ Campaign Strategy Segments

### 1. Core Supporters
- **Criteria**: High sentiment (>0.3) + High persuasion (>70)
- **Strategy**: Mobilize and activate
- **Tactics**: GOTV campaigns, Volunteer recruitment, Donation drives, Social media amplification
- **Messaging**: Reinforce commitment, highlight achievements, call to action

### 2. Persuadable Positive
- **Criteria**: Moderate sentiment (>0) + Medium persuasion (>50)
- **Strategy**: Convert to supporters
- **Tactics**: Targeted messaging, Policy explanations, Success stories, Community events
- **Messaging**: Build on positive sentiment, address concerns, provide detailed policy info

### 3. Undecided Neutral
- **Criteria**: Low sentiment (>-0.3) + Medium persuasion (>30)
- **Strategy**: Educate and engage
- **Tactics**: Educational content, Town halls, Direct outreach, Issue-based campaigns
- **Messaging**: Neutral, fact-based information, address key issues, build trust

### 4. Skeptical Low
- **Criteria**: Negative sentiment (>-0.6) + Low persuasion (>20)
- **Strategy**: Damage control
- **Tactics**: Fact-checking, Myth-busting, Testimonials, Limited engagement
- **Messaging**: Address misconceptions, provide counter-narratives, focus on common ground

### 5. Opposition
- **Criteria**: Very negative sentiment (≤-0.6) + Very low persuasion (≤20)
- **Strategy**: Minimal engagement
- **Tactics**: Monitor sentiment, Defensive messaging, Avoid confrontation
- **Messaging**: Respectful disagreement, focus on shared values, avoid polarization

## 📊 Usage Examples

### Basic Clustering
```python
# Auto-optimize cluster count with scaling
python scripts/cluster_voters.py
```

### Advanced Configuration
```python
from scripts.cluster_voters import run_kmeans

# Custom configuration
df, profiles = run_kmeans(
    n_clusters=6,         # Specific cluster count
    use_scaling=True,     # Feature standardization
    auto_optimize=False   # Skip auto-optimization
)
```

### Demo Mode (No Dependencies)
```python
# Run demonstration without backend dependencies
python scripts/test_clustering.py
```

## 📈 Analysis Output

### Cluster Analysis Report
- **Optimal K determination**: Silhouette score analysis
- **Centroid characteristics**: Feature-by-feature breakdown
- **Strategy assignment**: Automatic mapping to campaign strategies
- **Distribution analysis**: Voter count and percentage per segment

### Saved Results
- **cluster_analysis.json**: Complete analysis with centroids and strategies
- **Database updates**: segment_label and cluster_id fields updated
- **Strategy recommendations**: Detailed tactics and messaging per segment

## 🔧 Configuration Options

### Cluster Count Optimization
```python
def find_optimal_clusters(X, max_clusters=8):
    # Tests K from 2 to max_clusters
    # Returns K with highest silhouette score
```

### Feature Engineering
```sql
-- Enhanced voter features query
SELECT 
    voter_id, 
    sentiment, 
    persuasion_score,
    CASE 
        WHEN interest_label = 'core_supporter' THEN 4
        WHEN interest_label = 'leaning' THEN 3
        WHEN interest_label = 'undecided' THEN 2
        WHEN interest_label = 'opposition' THEN 1
        ELSE 2
    END as interest_numeric,
    LENGTH(message_text) as message_length,
    CASE WHEN topics LIKE '%economy%' THEN 1 ELSE 0 END as economy_interest,
    CASE WHEN topics LIKE '%security%' THEN 1 ELSE 0 END as security_interest
FROM voter_signals
```

### Strategy Assignment Logic
```python
def assign_strategy(sentiment, persuasion):
    if sentiment > 0.3 and persuasion > 70:
        return "core_supporters"
    elif sentiment > 0 and persuasion > 50:
        return "persuadable_positive"
    elif sentiment > -0.3 and persuasion > 30:
        return "undecided_neutral"
    elif sentiment > -0.6 and persuasion > 20:
        return "skeptical_low"
    else:
        return "opposition"
```

## 📋 Database Schema Updates

### Enhanced voter_signals Table
```sql
CREATE TABLE voter_signals (
    id SERIAL PRIMARY KEY,
    voter_id INT REFERENCES voters(id),
    message_text TEXT,
    topics JSONB,
    sentiment FLOAT,
    persuasion_score INT,
    interest_label VARCHAR(64),
    segment_label VARCHAR(128),    -- Campaign strategy key
    cluster_id INT,                -- Cluster assignment
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 🚀 Next Steps

### Production Deployment
1. **Install dependencies**: `pip install pandas scikit-learn`
2. **Configure database**: Update DATABASE_URL in environment
3. **Run clustering**: Execute `python scripts/cluster_voters.py`
4. **Monitor results**: Check cluster_analysis.json for insights

### Advanced Features
- **Real-time clustering**: Trigger on new voter data
- **A/B testing**: Compare strategy effectiveness
- **Dynamic thresholds**: Adjust strategy criteria based on performance
- **Multi-language support**: Localized campaign strategies

## 📊 Sample Results

Based on the demonstration with 15 sample voters:

| Segment | Count | Percentage | Strategy Focus |
|---------|-------|------------|----------------|
| Core Supporters | 3 | 20% | Mobilization |
| Persuadable Positive | 3 | 20% | Conversion |
| Undecided Neutral | 3 | 20% | Education |
| Skeptical Low | 2 | 13% | Damage Control |
| Opposition | 4 | 27% | Minimal Engagement |

### Centroid Analysis
- **Cluster 0 (Core)**: Sentiment: 0.8, Persuasion: 87.7
- **Cluster 1 (Persuadable)**: Sentiment: 0.3, Persuasion: 61.7
- **Cluster 2 (Undecided)**: Sentiment: -0.1, Persuasion: 40.0
- **Cluster 3 (Skeptical)**: Sentiment: -0.45, Persuasion: 27.5
- **Cluster 4 (Opposition)**: Sentiment: -0.78, Persuasion: 12.3

This clustering system provides data-driven voter segmentation with actionable campaign strategies for each segment.