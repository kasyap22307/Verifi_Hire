# VerifiHire

## AI-Powered Recruitment Fraud Intelligence Platform

VerifiHire is an Explainable AI-based platform that helps students, job seekers, and fresh graduates identify fraudulent job and internship postings before they share personal information or make payments.

## Problem Statement

Online recruitment platforms are increasingly targeted by scammers who post fake jobs and internships.

Common fraud patterns include:

- Registration fee scams
- Security deposit scams
- Training fee scams
- Identity theft attempts
- Phishing websites
- Fake recruiters
- Unrealistic salary offers

VerifiHire aims to detect these threats and provide users with an explainable risk assessment.

---

## Features

### Risk Score Generation
Generate a fraud risk score from 0 to 100.

### Risk Level Classification
- Low Risk
- Medium Risk
- High Risk

### Cybersecurity Analysis
- Email Domain Verification
- URL & Website Analysis
- Domain Reputation Checks
- Phishing Indicator Detection

### Fraud Detection
- Registration Fee Detection
- Deposit Requirement Detection
- Personal Data Request Detection
- Social Engineering Detection

### Explainable AI
Provide reasons why a posting is risky.

### Security Assessment
Provide reasons why a posting appears legitimate.

### Recommendations
Suggest safe next steps for users.

---

## Technology Stack

### Frontend
- React

### Backend
- FastAPI

### Database
- MySQL

### Machine Learning
- Scikit-learn
- Logistic Regression
- Random Forest

### Vector Database
- ChromaDB

### RAG Framework
- LangChain

### LLM
- Llama 3.1

---

## Project Workflow

Job Posting

↓

Information Extraction

↓

Email Analysis

↓

Website Analysis

↓

Rule Engine

↓

Machine Learning Model

↓

RAG Knowledge Retrieval

↓

LLM Analysis

↓

Risk Score Generation

↓

Explainability Layer

↓

Final Report

---

## Output Example

Risk Score: 84/100

Risk Level: High Risk

Why Risky:
- Registration fee requested
- Suspicious Gmail address
- Urgency language detected

Why It Appears Legitimate:
- Company website exists
- Detailed job description available

Recommendation:
Verify company details before sharing personal information or making payments.

---

## Team

VerifiHire Development Team

Cybersecurity + FinTech + Explainable AI