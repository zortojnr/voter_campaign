import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import json


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///local.db")
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)


# Campaign strategies for different voter segments
CAMPAIGN_STRATEGIES = {
    "core_supporters": {
        "name": "Core Supporters",
        "description": "High sentiment, high persuasion - mobilize and activate",
        "tactics": ["GOTV campaigns", "Volunteer recruitment", "Donation drives", "Social media amplification"],
        "messaging": "Reinforce commitment, highlight achievements, call to action"
    },
    "persuadable_positive": {
        "name": "Persuadable Positive",
        "description": "Moderate-high sentiment, medium persuasion - convert to supporters",
        "tactics": ["Targeted messaging", "Policy explanations", "Success stories", "Community events"],
        "messaging": "Build on positive sentiment, address concerns, provide detailed policy info"
    },
    "undecided_neutral": {
        "name": "Undecided Neutral",
        "description": "Low sentiment, medium persuasion - educate and engage",
        "tactics": ["Educational content", "Town halls", "Direct outreach", "Issue-based campaigns"],
        "messaging": "Neutral, fact-based information, address key issues, build trust"
    },
    "skeptical_low": {
        "name": "Skeptical Low",
        "description": "Negative sentiment, low persuasion - damage control",
        "tactics": ["Fact-checking", "Myth-busting", "Testimonials", "Limited engagement"],
        "messaging": "Address misconceptions, provide counter-narratives, focus on common ground"
    },
    "opposition": {
        "name": "Opposition",
        "description": "Very negative sentiment, very low persuasion - minimal engagement",
        "tactics": ["Monitor sentiment", "Defensive messaging", "Avoid confrontation"],
        "messaging": "Respectful disagreement, focus on shared values, avoid polarization"
    }
}


def fetch_voter_features():
    """Fetch voter features with additional metrics for better clustering."""
    query = """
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
    """
    df = pd.read_sql(query, engine)
    df = df.fillna(0)
    
    # Create feature matrix with multiple dimensions
    feature_cols = ["sentiment", "persuasion_score", "interest_numeric", "message_length", 
                   "economy_interest", "security_interest"]
    X = df[feature_cols].values
    return df, X, feature_cols


def find_optimal_clusters(X, max_clusters=8):
    """Find optimal number of clusters using elbow method and silhouette score."""
    inertias = []
    silhouette_scores = []
    K_range = range(2, max_clusters + 1)
    
    for k in K_range:
        kmeans = KMeans(n_clusters=k, n_init=10, random_state=42)
        labels = kmeans.fit_predict(X)
        inertias.append(kmeans.inertia_)
        silhouette_scores.append(silhouette_score(X, labels))
    
    # Find elbow point (simplified)
    optimal_k = K_range[np.argmax(silhouette_scores)]
    
    print("Cluster Analysis:")
    for i, k in enumerate(K_range):
        print(f"K={k}: Inertia={inertias[i]:.2f}, Silhouette={silhouette_scores[i]:.3f}")
    
    print(f"\nOptimal K based on silhouette score: {optimal_k}")
    return optimal_k


def analyze_centroids(kmeans_model, feature_names, scaler=None):
    """Analyze cluster centroids to understand segment characteristics."""
    centroids = kmeans_model.cluster_centers_
    
    if scaler:
        # Inverse transform to get original scale
        centroids = scaler.inverse_transform(centroids)
    
    print("\n=== CLUSTER CENTROID ANALYSIS ===")
    segment_profiles = {}
    
    for i, centroid in enumerate(centroids):
        print(f"\nCluster {i}:")
        profile = {}
        for j, feature in enumerate(feature_names):
            value = centroid[j]
            profile[feature] = value
            print(f"  {feature}: {value:.3f}")
        
        # Assign strategy based on sentiment and persuasion
        sentiment = profile.get('sentiment', 0)
        persuasion = profile.get('persuasion_score', 0)
        
        if sentiment > 0.3 and persuasion > 70:
            strategy_key = "core_supporters"
        elif sentiment > 0 and persuasion > 50:
            strategy_key = "persuadable_positive"
        elif sentiment > -0.3 and persuasion > 30:
            strategy_key = "undecided_neutral"
        elif sentiment > -0.6 and persuasion > 20:
            strategy_key = "skeptical_low"
        else:
            strategy_key = "opposition"
        
        profile['strategy'] = strategy_key
        segment_profiles[i] = profile
        
        strategy = CAMPAIGN_STRATEGIES[strategy_key]
        print(f"  → Strategy: {strategy['name']}")
        print(f"  → Description: {strategy['description']}")
    
    return segment_profiles


def assign_campaign_strategies(df, labels, segment_profiles):
    """Assign campaign strategies to voters based on their cluster."""
    df['cluster_id'] = labels
    df['strategy_key'] = df['cluster_id'].map(lambda x: segment_profiles[x]['strategy'])
    df['strategy_name'] = df['strategy_key'].map(lambda x: CAMPAIGN_STRATEGIES[x]['name'])
    
    print("\n=== SEGMENT DISTRIBUTION ===")
    strategy_counts = df['strategy_name'].value_counts()
    for strategy, count in strategy_counts.items():
        percentage = (count / len(df)) * 100
        print(f"{strategy}: {count} voters ({percentage:.1f}%)")
    
    return df


def run_kmeans(n_clusters=None, use_scaling=True, auto_optimize=True):
    """Enhanced KMeans clustering with configuration options."""
    print("=== VOTER SEGMENTATION ANALYSIS ===")
    
    # Fetch data
    df, X, feature_names = fetch_voter_features()
    print(f"Loaded {len(df)} voter records with {len(feature_names)} features")
    
    # Optional feature scaling
    scaler = None
    if use_scaling:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        print("Applied feature scaling")
    else:
        X_scaled = X
    
    # Determine optimal clusters
    if auto_optimize and n_clusters is None:
        n_clusters = find_optimal_clusters(X_scaled)
    elif n_clusters is None:
        n_clusters = 5
    
    print(f"\nRunning KMeans with {n_clusters} clusters...")
    
    # Fit KMeans
    kmeans = KMeans(n_clusters=n_clusters, n_init=10, random_state=42)
    labels = kmeans.fit_predict(X_scaled)
    
    # Analyze centroids
    segment_profiles = analyze_centroids(kmeans, feature_names, scaler)
    
    # Assign strategies
    df = assign_campaign_strategies(df, labels, segment_profiles)
    
    # Persist results
    with engine.begin() as conn:
        for idx, row in df.iterrows():
            conn.execute(
                f"""UPDATE voter_signals 
                   SET segment_label = '{row['strategy_key']}',
                       cluster_id = {int(row['cluster_id'])}
                   WHERE voter_id = {int(row['voter_id'])}"""
            )
    
    print(f"\n✅ Updated segments for {len(df)} voters")
    
    # Save analysis results
    analysis_results = {
        "n_clusters": n_clusters,
        "segment_profiles": segment_profiles,
        "campaign_strategies": CAMPAIGN_STRATEGIES,
        "feature_names": feature_names,
        "distribution": df['strategy_name'].value_counts().to_dict()
    }
    
    with open("cluster_analysis.json", "w") as f:
        json.dump(analysis_results, f, indent=2, default=str)
    
    print("📊 Saved detailed analysis to cluster_analysis.json")
    return df, segment_profiles


if __name__ == "__main__":
    # Configuration options
    run_kmeans(
        n_clusters=None,      # Auto-optimize if None
        use_scaling=True,     # Standardize features
        auto_optimize=True    # Find optimal K
    )