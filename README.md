<p align="center">
  <img src="assets/banner.png" alt="SportsPulse AI Banner" width="100%">
</p>

# 🏆 SportsPulse AI

> **An AI-powered daily sports newsletter built with AWS serverless services.**
# 🏆 SportsPulse AI

> **An AI-powered daily sports newsletter built with AWS serverless services.**

SportsPulse AI is a fully serverless application that automatically collects the latest sports updates, generates an AI-powered newsletter using Amazon Bedrock, and delivers it to your inbox using Amazon SES. The entire workflow is scheduled with Amazon EventBridge Scheduler, enabling a hands-free daily sports briefing.

---

## 🚀 Features

- ⚽ Fetches the latest Football updates
- 🏏 Fetches the latest Cricket updates
- 🏎️ Fetches the latest Formula 1 updates
- 🤖 Generates AI-powered summaries with Amazon Bedrock (Nova Lite)
- 📧 Sends HTML newsletters via Amazon SES
- ⏰ Runs automatically every day with Amazon EventBridge Scheduler
- ☁️ Fully serverless AWS architecture

---

# 🏗️ Architecture

![Architecture](assets/architecture-diagram.png)

### Workflow

```
EventBridge Scheduler
        │
        ▼
   AWS Lambda
        │
        ▼
   API-SPORTS APIs
   ⚽ Football
   🏏 Cricket
   🏎️ Formula 1
        │
        ▼
 Amazon Bedrock
 (Nova Lite)
        │
        ▼
 Amazon SES
        │
        ▼
 User's Inbox
```

---

# 🛠️ AWS Services Used

| Service | Purpose |
|----------|---------|
| AWS Lambda | Executes the application logic |
| Amazon EventBridge Scheduler | Triggers the application automatically |
| Amazon Bedrock | Generates AI-powered sports summaries |
| Amazon SES | Sends the newsletter via email |
| Amazon CloudWatch | Stores execution logs and monitoring |

---

# 📸 Project Screenshots

### Lambda Execution

![Lambda Success](screenshots/lambda-success.png)

---

### EventBridge Scheduler

![EventBridge Scheduler](screenshots/eventbridge-scheduler.png)

---

### CloudWatch Logs

![CloudWatch Logs](screenshots/cloudwatch-logs.png)

---

### Newsletter Preview

![Newsletter Preview](screenshots/email-preview.png)

---

# 📂 Project Structure

```text
SportsPulse-AI/
│
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── event.json
│
├── lambda_function.py
├── football.py
├── cricket.py
├── formula1.py
├── bedrock.py
├── ses_email.py
│
├── assets/
│   └── architecture-diagram.png
│
└── screenshots/
    ├── lambda-success.png
    ├── cloudwatch-logs.png
    ├── eventbridge-scheduler.png
    └── email-preview.png
```

---

# ⚙️ Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```text
SPORTS_API_KEY
MODEL_ID
AWS_REGION
SENDER_EMAIL
RECIPIENT_EMAIL
```

### 4. Deploy

- Package the application for AWS Lambda
- Upload the deployment package
- Configure the environment variables
- Verify sender and recipient emails in Amazon SES
- Create an Amazon EventBridge Scheduler
- Test the Lambda function

---

# 📧 Sample Newsletter

```
🏆 SportsPulse Daily

⚽ Football
Latest football highlights...

🏏 Cricket
Latest cricket updates...

🏎️ Formula 1
Latest Formula 1 news...

🧠 AI Matchday Summary

Generated using Amazon Bedrock.
```

---

# 💡 Challenges Faced

- Packaging Python dependencies for AWS Lambda
- Configuring Amazon Bedrock model access
- Setting up Amazon SES email verification
- Handling third-party sports API limitations
- Automating daily execution with EventBridge Scheduler

---

# 🚀 Future Enhancements

- Team-specific subscriptions
- Live score notifications
- Weekly AI match analysis
- Personalized newsletters
- Additional sports coverage
- Enhanced HTML email templates

---

# 🧰 Tech Stack

- Python
- AWS Lambda
- Amazon Bedrock (Nova Lite)
- Amazon SES
- Amazon EventBridge Scheduler
- Amazon CloudWatch
- API-SPORTS

---

# 📄 License

This project is licensed under the MIT License.

---

<div align="center">

### ⭐ If you found this project interesting, consider giving it a star!

**Built with ❤️ using AWS Serverless Services**

</div>
