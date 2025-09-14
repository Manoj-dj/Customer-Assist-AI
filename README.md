# 🚀 Customer-Assist-AI

**An intelligent AI-powered smart kiosk customer assistance system that automatically detects when customers need help**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![YOLO](https://img.shields.io/badge/YOLO-11n-orange.svg)](https://ultralytics.com/)
[![Accuracy](https://img.shields.io/badge/Model%20Accuracy-98.9%25-brightgreen.svg)]()
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 **Overview**

Customer-Assist-AI is a **state-of-the-art AI-powered smart kiosk customer assistance system** that revolutionizes customer service by automatically detecting when customers need help. Using advanced computer vision and real-time emotion detection, this system proactively identifies customers showing signs of confusion or frustration, enabling staff to provide timely assistance.

The system leverages a custom-trained **YOLO11n model with 98.9% accuracy** on emotion detection, integrated with **ESP32-CAM** video streaming and a professional web dashboard for real-time monitoring and instant staff alerts.

## ✨ **Key Features**

### 🎥 **Real-Time Video Processing**
- **ESP32-CAM Integration** - Live video streaming at 10 FPS
- **YOLO11n Model** - 98.9% mAP50 accuracy on 5 emotion classes
- **CPU Optimized** - Efficient inference on standard hardware
- **Real-time Analysis** - Sub-second emotion detection

### 🧠 **Intelligent Alert System**
- **Smart Filtering** - 5 consecutive frame detection to prevent false positives
- **Cooldown Management** - 30-epoch cooldown to avoid alert spam
- **Confidence Scoring** - 70% threshold with detailed confidence reporting
- **State Machine Logic** - Normal → Alert → Cooldown state transitions

### 📱 **Professional Dashboard**
- **Real-time Monitoring** - System health, camera status, model performance
- **Live Alerts** - Instant customer assistance notifications
- **WebSocket Integration** - Real-time updates without page refresh
- **Responsive Design** - Professional blue-white UI/UX
- **Multi-device Support** - Desktop and mobile compatible

### 🔔 **Instant Notifications**
- **WebSocket Alerts** - Real-time staff notifications
- **Toast Messages** - Popup notifications with sound alerts
- **Confidence Display** - Alert priority based on detection confidence
- **Timestamp Tracking** - Detailed alert history and response times


## 🎯 **Emotion Detection Classes**

The system is trained to detect **5 distinct emotional states**:

| Class ID | Emotion | Description | Alert Trigger |
|----------|---------|-------------|---------------|
| 0 | **Confusion** | Customer appears lost or uncertain | ✅ Yes |
| 1 | **Engaged** | Customer actively using kiosk | ❌ No |
| 2 | **Frustration** | Customer showing signs of irritation | ✅ Yes |
| 3 | **Sleepy** | Customer appears tired or disengaged | ❌ No |
| 4 | **Yawning** | Customer yawning or bored | ❌ No |

**Target Classes for Assistance**: `Confusion` and `Frustration`

## 🚀 **Quick Start Guide**

### **Prerequisites**
- **Python 3.8+** (Python 3.11+ recommended)
- **ESP32-CAM** module with video streaming capability
- **Trained YOLO11n model** (included in repository)
- **4GB+ RAM** (8GB recommended for optimal performance)


### **Alert Sensitivity Levels**
| Level | Consecutive Frames | Confidence | Use Case |
|-------|-------------------|------------|----------|
| **High** | 3 frames | 60% | Busy environments |
| **Medium** | 5 frames | 70% | **Recommended** |
| **Low** | 7 frames | 80% | Quiet environments |

## 📊 **Performance Metrics**

### **Model Performance**
- **Overall Accuracy**: 98.9% mAP50
- **Confusion Detection**: 93.5% precision, 93.5% recall
- **Frustration Detection**: 89.6% precision, 95.8% recall
- **Processing Speed**: ~10 FPS on CPU
- **Inference Time**: <100ms per frame

### **System Performance**
- **Alert Latency**: <500ms from detection to dashboard
- **False Positive Rate**: <2% with consecutive filtering
- **Memory Usage**: ~200MB during operation
- **CPU Usage**: ~15-25% on modern processors

## 📡 **API Documentation**

### **REST Endpoints**

| Method | Endpoint | Description | Response |
|--------|----------|-------------|----------|
| `GET` | `/health` | System health check | `{"status": "healthy"}` |
| `GET` | `/api/v1/alerts/status` | System status & metrics | System status object |
| `GET` | `/api/v1/config` | AI configuration settings | Configuration object |
| `POST` | `/api/v1/alerts/send` | Manual alert (testing) | Alert response |

### **WebSocket Endpoint**
- **URL**: `ws://localhost:8000/ws/alerts`
- **Purpose**: Real-time alert notifications
- **Message Format**:

## 📊 **Project Statistics**

- **Lines of Code**: ~2,500+
- **Model Parameters**: 2.58M (YOLO11n)
- **Training Dataset**: 3,984 cleaned images across 5 classes
- **Development Time**: 3+ months
- **Accuracy Achieved**: 98.9% mAP50

---

