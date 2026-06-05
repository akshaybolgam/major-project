import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import pandas as pd
import numpy as np

def maximize_plot():
    """Helper to ensure plot layout is tight."""
    plt.tight_layout()

def plot_to_base64():
    """Converts current matplotlib plot to base64 string."""
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    plt.close()  # Clear the plot
    graphic = base64.b64encode(image_png)
    return graphic.decode('utf-8')

def generate_confusion_matrix(cm_data):
    """
    Generate Confusion Matrix Heatmap.
    cm_data: 2x2 list or array
    """
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm_data, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Real', 'Fake'], yticklabels=['Real', 'Fake'])
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    return plot_to_base64()

def generate_feature_importance(feature_importances):
    """
    Generate Feature Importance Bar Plot.
    feature_importances: dict {feature: importance} OR {'type': ..., 'values': [...]}
    """
    if not feature_importances:
        return None
        
    # Handle the structure from train.py: {"type": "tree", "values": [...]}
    if "values" in feature_importances and isinstance(feature_importances["values"], list):
        vals = feature_importances["values"]
        # Hardcoded numeric features from train.py (last 11 features)
        numeric_features = [
            "followers_count", "following_count", "tweet_count", "bio_length", 
            "username_length", "followers_following_ratio", "account_age_days", 
            "has_profile_image", "graph_degree_centrality", 
            "graph_clustering_coefficient", "graph_betweenness_centrality"
        ]
        
        # If lengths match exactly (no text features used?)
        if len(vals) == len(numeric_features):
            names = numeric_features
        # If more values than numeric features (text features included)
        elif len(vals) > len(numeric_features):
            num_text = len(vals) - len(numeric_features)
            names = [f"Text_Feature_{i}" for i in range(num_text)] + numeric_features
        # Fallback if fewer values than expected (shouldn't happen with current train.py but getting safe)
        else:
            names = [f"Feature_{i}" for i in range(len(vals))]
            
        data = list(zip(names, vals))
        df = pd.DataFrame(data, columns=['Feature', 'Importance'])
    else:
        # Fallback for simple dict {feature: importance}
        df = pd.DataFrame(list(feature_importances.items()), columns=['Feature', 'Importance'])

    # Sort and take top 10
    # Abs value for linear model coefficients
    df['AbsImportance'] = df['Importance'].abs()
    df = df.sort_values(by='AbsImportance', ascending=False).head(10)
    
    plt.figure(figsize=(10, 6)) # Unchanged size
    # Fix seaborn warning: assign x to hue and set legend=False
    sns.barplot(x='Importance', y='Feature', data=df, hue='Importance', palette='viridis', legend=False)
    plt.title('Top 10 Feature Importances')
    plt.xlabel('Importance (Absolute Value/Coefficient)')
    return plot_to_base64()

def generate_class_distribution(dist_data):
    """
    Generate Class Distribution Bar Plot.
    dist_data: dict {'Real': count, 'Fake': count}
    """
    plt.figure(figsize=(6, 5))
    keys = list(dist_data.keys())
    values = list(dist_data.values())
    # Fix seaborn warning: assign x to hue
    sns.barplot(x=keys, y=values, hue=keys, palette=['#10B981', '#EF4444'], legend=False)
    plt.title('Training Class Distribution')
    plt.ylabel('Count')
    return plot_to_base64()

def generate_correlation_heatmap(corr_data):
    """
    Generate Correlation Heatmap.
    corr_data: dict of dicts (correlation matrix)
    """
    if not corr_data:
        return None
        
    df = pd.DataFrame(corr_data)
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(df, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5)
    plt.title('Feature Correlation Matrix')
    return plot_to_base64()

def generate_model_comparison(models_data):
    """
    Generate Model Comparison Bar Plot (Accuracy & F1).
    models_data: dict {model_name: {accuracy: float, f1: float, ...}}
    """
    if not models_data:
        return None
        
    data = []
    for model, metrics in models_data.items():
        data.append({'Model': model, 'Metric': 'Accuracy', 'Value': metrics.get('accuracy', 0)})
        data.append({'Model': model, 'Metric': 'F1 Score', 'Value': metrics.get('f1', 0)})
        
    df = pd.DataFrame(data)
    
    plt.figure(figsize=(8, 5))
    sns.barplot(x='Model', y='Value', hue='Metric', data=df, palette='muted')
    plt.title('Model Performance Comparison')
    plt.ylim(0, 1.1)
    return plot_to_base64()

def generate_feature_averages(avg_data):
    """
    Generate Grouped Bar Plot for Feature Averages (Real vs Fake).
    avg_data: dict {'Real': {feat: val...}, 'Fake': {feat: val...}}
    """
    if not avg_data:
        return None
    
    real_data = avg_data.get("Real", {})
    fake_data = avg_data.get("Fake", {})
    
    # Identify common keys
    features = list(real_data.keys())
    # Filter out label if present, though it shouldn't be
    features = [f for f in features if f != 'label']
    
    # Prepare data for plotting
    plot_data = []
    for f in features:
        # Avoid plotting features with 0 values or very small values if desired, 
        # but let's show all for now.
        plot_data.append({'Feature': f, 'Type': 'Real', 'Value': real_data.get(f, 0)})
        plot_data.append({'Feature': f, 'Type': 'Fake', 'Value': fake_data.get(f, 0)})
        
    df = pd.DataFrame(plot_data)
    
    plt.figure(figsize=(12, 6))
    # Log scale to handle vast differences in magnitude (e.g. followers vs age)
    g = sns.barplot(x='Feature', y='Value', hue='Type', data=df, palette=['#10B981', '#EF4444'])
    g.set_yscale("log")
    plt.title('Average Feature Values (Log Scale)')
    plt.xticks(rotation=45, ha='right')
    plt.ylabel('Average Value (Log scale)')
    return plot_to_base64()

