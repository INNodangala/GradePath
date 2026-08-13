# GradePath

A career and university guidance web app for South African high school learners (Grades 9-12).

## Features

- **APS Calculation**: Automatically calculates your Admission Point Score
- **APS Tracking**: Track your progress over time with charts
- **Subject Analysis**: Identify your strong and weak subjects
- **Career Guidance**: Find careers that match your strengths
- **University Explorer**: Browse South African universities
- **Course Matching**: See which courses you qualify for
- **Eligibility Engine**: Check if you meet university requirements
- **Improvement Suggestions**: Get personalised advice on what to improve

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

1. Navigate to the GradePath directory:
   ```bash
   cd GradePath
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser and go to:
   ```
   http://localhost:5000
   ```

## Usage

1. **Register** a new account with your grade level
2. **Enter your marks** for each subject
3. **View your dashboard** to see:
   - Your current APS
   - Strong and weak subjects
   - Career matches
   - Course recommendations
4. **Explore careers** to find paths that suit you
5. **Browse universities** and courses
6. **Check eligibility** for specific courses

## Project Structure

```
GradePath/
├── app.py              # Flask application
├── database.py         # Database operations
├── aps.py              # APS calculation
├── ml_model.py         # Machine learning
├── career.py           # Career guidance
├── eligibility.py      # Eligibility engine
├── requirements.txt    # Python dependencies
├── data/               # Training data
├── models/             # ML models
├── templates/          # HTML templates
├── static/             # CSS, JS, images
└── tests/              # Test files
```

## APS Scale

| Mark Range | Points |
|------------|--------|
| 80-100     | 7      |
| 70-79      | 6      |
| 60-69      | 5      |
| 50-59      | 4      |
| 40-49      | 3      |
| 30-39      | 2      |
| 0-29       | 1      |

## Disclaimer

GradePath provides estimates and guidance only. Official university admission requirements always take priority. Always confirm the latest requirements with the university before applying.

## License

This project is for educational purposes.
