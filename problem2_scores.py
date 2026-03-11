import json
import os

# Ensure matplotlib can write its config/cache in restricted environments.
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.getcwd(), ".matplotlib"))
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
import requests

DEFAULT_SCORES_API_URL = os.environ.get("SCORES_API_URL", "").strip()

def fetch_student_scores():
    print("Fetching student score data...")
    if DEFAULT_SCORES_API_URL:
        try:
            response = requests.get(DEFAULT_SCORES_API_URL, timeout=15)
            response.raise_for_status()
            data = response.json()
            if isinstance(data, list):
                return data
            raise ValueError("API did not return a JSON list")
        except Exception as e:
            print(f"Failed to fetch from API ({e}). Falling back to mock data.")

    # Fallback mocked JSON data simulating an API response
    mock_api_response = '''
    [
        {"name": "Alice", "score": 85},
        {"name": "Bob", "score": 92},
        {"name": "Charlie", "score": 78},
        {"name": "David", "score": 90},
        {"name": "Eve", "score": 88}
    ]
    '''
    return json.loads(mock_api_response)

def process_and_visualize_data(data):
    if not data:
        print("No data available")
        return

    names = [student['name'] for student in data]
    scores = [student['score'] for student in data]
    
    # Calculate average
    average_score = sum(scores) / len(scores)
    print(f"Calculated Average Score: {average_score:.2f}")

    # Plotting the data
    plt.figure(figsize=(8, 5))
    colors = ['#4A90E2', '#50E3C2', '#F5A623', '#D0021B', '#BD10E0']
    plt.bar(names, scores, color=colors)
    
    # Add a horizontal line for the average
    plt.axhline(y=average_score, color='black', linestyle='--', label=f'Average ({average_score:.2f})')
    
    plt.xlabel('Students')
    plt.ylabel('Test Scores')
    plt.title('Student Test Scores Visualization')
    plt.ylim(0, 100)
    plt.legend()
    
    output_filename = 'student_scores_chart.png'
    plt.savefig(output_filename)
    print(f"Chart saved successfully as {output_filename}")

if __name__ == "__main__":
    # Ensure matplotlib is installed: pip install matplotlib
    data = fetch_student_scores()
    process_and_visualize_data(data)
