🛡️ AI-Driven Intrusion Detection System (IDS)
https://img.shields.io/badge/Python-3.8%252B-blue
https://img.shields.io/badge/Machine%2520Learning-Random%2520Forest-orange
https://img.shields.io/badge/Web%2520Dashboard-Flask%2520%252B%2520Socket.io-green
https://img.shields.io/badge/Security-Cybersecurity-red
https://img.shields.io/badge/Accuracy-95.67%2525-brightgreen
https://img.shields.io/badge/License-MIT-lightgrey

A real-time AI-powered Intrusion Detection System that detects network attacks using Machine Learning with 95%+ accuracy. Features an interactive web dashboard, real-time monitoring, and intelligent threat detection.

🎯 Features
🤖 AI-Powered Detection: Random Forest classifier with 95.67% accuracy

🌐 Real-time Monitoring: Live network traffic analysis and simulation

📊 Interactive Dashboard: Beautiful web interface with real-time updates

🚨 Multi-Attack Detection: Brute force, DDoS, port scanning, reconnaissance

🔔 Smart Alerting: Persistent alert logging and management system

📈 Performance Analytics: Detailed model performance metrics and visualizations

⚡ Real-time Updates: WebSocket-based live data streaming

🎯 Professional UI: Modern, responsive dashboard design

🏗️ Architecture
text
AI-IDS-Project/
├── app/                    # Web application
│   ├── static/            # CSS, JavaScript, images
│   ├── templates/         # HTML templates
│   └── app.py            # Main Flask application
├── scripts/               # AI models and utilities
│   ├── training/          # Model training scripts
│   └── utils/             # Utility scripts
├── models/                # Trained machine learning models
├── data/                  # Datasets and training data
├── logs/                  # Alert logs and system logs
├── requirements.txt       # Python dependencies
└── README.md             # Project documentation
🚀 Quick Start
Prerequisites
Python 3.8 or higher

pip package manager

Installation
Clone the repository

bash
git clone https://github.com/toshalmahajan/ai-ids-project.git
cd ai-ids-project
Set up virtual environment

bash
python -m venv ids-env
source ids-env/bin/activate  # On Windows: ids-env\Scripts\activate
Install dependencies

bash
pip install -r requirements.txt
Train the AI model

bash
python scripts/training/train_model.py
Start the system

bash
python app/app.py
Access the dashboard
Open http://localhost:5001 in your browser

📊 Demo
Real-time Detection
Click "Start Monitoring" in the dashboard to see live traffic analysis

AI model detects attacks with high accuracy in real-time

Watch interactive alerts and statistics update live

Attack Simulation
bash
# Generate test attacks to see the system in action
python scripts/utils/network_monitor.py
Dashboard Features
Real-time traffic monitoring

Live attack alerts with severity levels

System performance statistics

AI model accuracy metrics

Historical alert logs

🧠 AI Model Performance
Metric	Score	Description
Accuracy	95.67%	Overall prediction accuracy
Precision	95.0%	Attack detection precision
Recall	94.0%	Attack detection recall rate
F1-Score	94.5%	Balanced precision-recall score
AUC Score	0.9912	Area Under ROC Curve
Detected Attack Types
Brute Force Attacks: Multiple failed authentication attempts

DDoS Attacks: Denial of Service traffic patterns

Port Scanning: Systematic port reconnaissance

Network Reconnaissance: Suspicious probing activity

🔧 Technical Details
Machine Learning
Algorithm: Random Forest Classifier

Training Data: 15,000+ labeled network traffic samples

Features: Duration, protocol, source/destination bytes, packet count, connection state, port numbers

Training Time: ~2 minutes on standard hardware

Inference Speed: Real-time (< 100ms per prediction)

Technologies Used
Backend: Python, Flask, Scikit-learn, Pandas, NumPy

Frontend: HTML5, CSS3, JavaScript, Chart.js, Socket.io

Real-time Communication: WebSockets, Socket.io

Data Processing: Pandas, NumPy, Scikit-learn

Network Analysis: PyShark, Scapy (for real packet capture)

System Requirements
Python: 3.8+

RAM: 4GB+ (8GB recommended)

Storage: 1GB free space

OS: Windows, macOS, Linux

📁 Project Structure
Key Files & Directories
Core Application
app/app.py - Main Flask application with WebSocket support

app/templates/dashboard.html - Interactive web dashboard

app/static/ - CSS, JavaScript, and assets

AI & Machine Learning
scripts/training/train_model.py - AI model training pipeline

scripts/utils/network_monitor.py - Real-time traffic monitoring

scripts/utils/dataset_generator.py - Synthetic data generation

scripts/utils/simple_alert_manager.py - Alert management system

Data & Models
models/ids_random_forest.pkl - Trained AI model

models/scaler.pkl - Feature normalization scaler

data/raw/network_traffic.csv - Training dataset

logs/alerts.json - Alert history and logs

🎓 Use Cases
Academic Projects
Machine learning applications in cybersecurity

Real-time web application development

Network security and intrusion detection research

AI/ML system design and implementation

Professional Applications
Enterprise network security monitoring

Cybersecurity threat detection

AI-powered security analytics

Educational tool for network security

Learning Objectives
Full-stack Python web development

Machine learning model deployment

Real-time data processing

Cybersecurity fundamentals

Professional software engineering practices

🔍 How It Works
1. Data Generation & Training
Synthetic network traffic data generation

Labeled datasets for normal and attack patterns

Model training with cross-validation

2. Real-time Monitoring
Continuous traffic analysis

Feature extraction from network patterns

AI model inference for threat detection

3. Alert Management
Real-time alert generation

Severity-based alert classification

Persistent alert logging

Dashboard visualization

4. Web Dashboard
Live data streaming via WebSockets

Interactive charts and statistics

Responsive design for all devices

🤝 Contributing
Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

Development Setup
Fork the repository

Create a feature branch (git checkout -b feature/AmazingFeature)

Commit your changes (git commit -m 'Add some AmazingFeature')

Push to the branch (git push origin feature/AmazingFeature)

Open a Pull Request

Development Guidelines
Follow PEP 8 Python style guide

Add comments for complex logic

Update documentation for new features

Test changes thoroughly before submitting

📄 License
This project is licensed under the MIT License - see the LICENSE file for details.

👨‍💻 Author
Toshal Mahajan

GitHub: @toshalmahajan

Project: AI Intrusion Detection System

🙏 Acknowledgments
Scikit-learn team for excellent machine learning libraries

Flask community for the lightweight web framework

Cybersecurity researchers for attack pattern analysis

Open-source community for continuous inspiration

📞 Support
If you have any questions or need help with setup:

Check the Issues page

Create a new issue with detailed description

Provide system information and error logs

🚀 Future Enhancements
Deep learning model integration

Real packet capture implementation

Mobile application for alerts

Cloud deployment options

Advanced threat intelligence feeds

Multi-user dashboard support

Automated response actions

⭐ If you find this project helpful, please give it a star on GitHub!

🛡️ Protecting Networks with Artificial Intelligence
Built with ❤️ using Python, Flask, and Scikit-learn
