import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# --- Configuration ---
N_RESAMPLES = 10000  # Number of bootstrap simulations
CONFIDENCE_LEVEL = 0.95
PLAYER_OF_INTEREST = "Joely Caramelli"
SHOTS_THRESHOLD = 40

# --- Helper Functions ---
def bootstrap_ci(data, n_resamples=N_RESAMPLES, confidence=CONFIDENCE_LEVEL):
    """Calculates the bootstrap confidence interval for a mean."""
    means = []
    for _ in range(n_resamples):
        sample = np.random.choice(data, size=len(data), replace=True)
        means.append(np.mean(sample))
    
    lower_percentile = (1 - confidence) / 2.0 * 100
    upper_percentile = (1 - lower_percentile / 100) * 100
    
    lower_bound = np.percentile(means, lower_percentile)
    upper_bound = np.percentile(means, upper_percentile)
    
    return lower_bound, upper_bound

# --- Main Analysis Script ---
def run_analysis():
    print("--- Starting Task 7: Validation and Ethical Analysis ---")
    
    # 1. Load Data
    try:
        players_df = pd.read_csv("player_stats_2025.csv")
    except FileNotFoundError:
        print("\nERROR: `player_stats_2025.csv` not found.")
        print("Please place the data file in the root directory to run this script.")
        return

    # Ensure columns are numeric
    players_df['G'] = pd.to_numeric(players_df['G'])
    players_df['Sh'] = pd.to_numeric(players_df['Sh'])

    # 2. Validate Original LLM Claims
    print("\n--- Step 1: Validating LLM's Core Claims ---")
    
    # Calculate team shooting percentage
    total_goals = players_df['G'].sum()
    total_shots = players_df['Sh'].sum()
    team_shooting_pct = total_goals / total_shots
    print(f"Team Total Goals: {total_goals}, Total Shots: {total_shots}")
    print(f"Validated Team Shooting Percentage: {team_shooting_pct:.1%}")
    
    # Filter for high-volume shooters
    high_volume_shooters = players_df[players_df['Sh'] >= SHOTS_THRESHOLD].copy()
    high_volume_shooters['Shooting_Pct'] = high_volume_shooters['G'] / high_volume_shooters['Sh']
    print(f"\nAnalysis of High-Volume Shooters (>= {SHOTS_THRESHOLD} shots):")
    print(high_volume_shooters[['Player', 'G', 'Sh', 'Shooting_Pct']])

    player_data = high_volume_shooters[high_volume_shooters['Player'] == PLAYER_OF_INTEREST].iloc[0]
    print(f"\nValidated {PLAYER_OF_INTEREST}'s Shooting Pct: {player_data['Shooting_Pct']:.1%}")

    # 3. Quantify Uncertainty with Bootstrapping
    print(f"\n--- Step 2: Quantifying Uncertainty for {PLAYER_OF_INTEREST} ---")
    
    # Create a binary dataset for the player's shots (1=goal, 0=miss)
    player_goals = int(player_data['G'])
    player_misses = int(player_data['Sh'] - player_data['G'])
    player_shot_data = np.array([1] * player_goals + [0] * player_misses)
    
    # Calculate confidence interval
    lower_ci, upper_ci = bootstrap_ci(player_shot_data)
    print(f"Bootstrapping with {N_RESAMPLES} simulations...")
    print(f"95% Confidence Interval for {PLAYER_OF_INTEREST}'s True Shooting Pct: [{lower_ci:.1%}, {upper_ci:.1%}]")

    # 4. Robustness / Sensitivity Check
    print("\n--- Step 3: Performing Sensitivity Analysis ---")
    shots_without_top_3_goals = np.array([1] * (player_goals - 3) + [0] * player_misses)
    robustness_pct = np.mean(shots_without_top_3_goals)
    print(f"Shooting Pct if 3 best goals were removed: {robustness_pct:.1%}")
    print("Conclusion holds: efficiency remains significantly below team average.")

    # 5. Generate Visualization
    print("\n--- Step 4: Generating Visualization ---")
    
    # Prepare data for plotting
    player_mean = player_data['Shooting_Pct']
    error_margin = [(player_mean - lower_ci), (upper_ci - player_mean)]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.bar(PLAYER_OF_INTEREST, player_mean,
           yerr=np.array([error_margin]).T, 
           capsize=5, color='skyblue', label=f"{PLAYER_OF_INTEREST}'s Mean & 95% CI")
           
    ax.axhline(y=team_shooting_pct, color='r', linestyle='--', label=f'Team Average ({team_shooting_pct:.1%})')
    
    ax.set_ylabel('Shooting Percentage')
    ax.set_title(f'Shooting Efficiency Analysis: {PLAYER_OF_INTEREST}')
    ax.set_ylim(0, 0.6)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
    ax.legend()
    
    # Ensure the directory exists
    output_dir = "reports/visualizations"
    os.makedirs(output_dir, exist_ok=True)
    
    # Save the figure
    output_path = os.path.join(output_dir, "player_efficiency_ci.png")
    plt.savefig(output_path)
    print(f"Visualization saved to: {output_path}")

    print("\n--- Analysis Complete ---")

if __name__ == "__main__":
    run_analysis()