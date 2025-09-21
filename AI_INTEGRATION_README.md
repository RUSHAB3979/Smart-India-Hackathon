# AI Integration for MCA eConsultation Platform

This document describes the AI integration features added to the MCA eConsultation platform, including sentiment analysis, summary generation, and insights using Ollama LLM.

## 🚀 Features

### AI-Powered Sentiment Analysis
- **Advanced Classification**: Uses Ollama LLM to classify comments into 4 categories:
  - Supportive
  - Opposed  
  - Suggesting an amendment
  - Asking a question
- **Confidence Scoring**: Provides confidence scores for each classification
- **Fallback Service**: Rule-based analysis when AI service is unavailable

### AI-Powered Summary Generation
- **Concise Summaries**: Generates professional summaries of stakeholder comments
- **Context-Aware**: Understands the context of MCA regulations and policies
- **Consistent Format**: Maintains consistent summary format across all comments

### AI-Powered Insights
- **Overall Analysis**: Provides comprehensive insights from all comments
- **Sentiment Distribution**: Advanced sentiment analysis across comment corpus
- **Trend Analysis**: Identifies patterns and trends in stakeholder feedback

## 🛠️ Technical Architecture

### AI Service Layer (`ai_service.py`)
- **AISentimentService**: Main AI service using Ollama LLM
- **FallbackSentimentService**: Rule-based fallback when AI unavailable
- **Automatic Fallback**: Seamlessly switches between AI and fallback services

### API Endpoints
- `POST /api/ai/sentiment` - AI sentiment analysis
- `POST /api/ai/summary` - AI summary generation  
- `GET /api/ai/insights` - AI insights generation
- `GET /api/ai/status` - AI service status check

### Integration Points
- **Flask App**: Updated `analyze_sentiment()` function uses AI service
- **Admin Dashboard**: Real-time AI service status indicator
- **React Components**: AI-powered features in admin interface

## 📋 Prerequisites

### Required Software
1. **Python 3.8+**
2. **Ollama** - Local LLM server
3. **Llama 3 Model** - AI model for analysis

### Python Dependencies
```bash
pip install -r requirements_ai.txt
```

## 🚀 Quick Start

### Option 1: Automated Setup
```bash
python setup_ai.py
```

### Option 2: Manual Setup

1. **Install Ollama**
   ```bash
   # Visit https://ollama.ai/ and install Ollama
   # Or use package manager:
   # macOS: brew install ollama
   # Linux: curl -fsSL https://ollama.ai/install.sh | sh
   ```

2. **Start Ollama Service**
   ```bash
   ollama serve
   ```

3. **Install Llama 3 Model**
   ```bash
   ollama pull llama3
   ```

4. **Install Python Dependencies**
   ```bash
   pip install -r requirements_ai.txt
   ```

5. **Start Flask Application**
   ```bash
   python app.py
   ```

## 🔧 Configuration

### AI Service Configuration
The AI service is configured in `ai_service.py`:

```python
# Ollama API URL (default: http://localhost:11434/api/generate)
OLLAMA_API_URL = "http://localhost:11434/api/generate"

# Model name (default: llama3)
MODEL_NAME = "llama3"
```

### Environment Variables
You can override default settings using environment variables:

```bash
export OLLAMA_URL="http://localhost:11434/api/generate"
export OLLAMA_MODEL="llama3"
```

## 📊 Usage

### Admin Dashboard
1. **Login as Admin**: Use `admin` / `admin123`
2. **AI Service Status**: Check the indicator in the header
3. **AI Features**: Available in all dashboard sections

### API Usage

#### Sentiment Analysis
```javascript
const response = await fetch('/api/ai/sentiment', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ comment: "I support this proposal" })
});
const data = await response.json();
console.log(data.sentiment);
```

#### Summary Generation
```javascript
const response = await fetch('/api/ai/summary', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ comment: "Long stakeholder comment..." })
});
const data = await response.json();
console.log(data.summary);
```

#### Insights Generation
```javascript
const response = await fetch('/api/ai/insights');
const data = await response.json();
console.log(data);
```

## 🔍 Monitoring

### AI Service Status
- **Green Indicator**: AI service available and working
- **Yellow Indicator**: Fallback service in use
- **Status API**: `/api/ai/status` for programmatic checking

### Logging
The AI service includes comprehensive logging:
- **Info**: Successful operations
- **Warning**: Fallback service usage
- **Error**: Service failures and errors

## 🛠️ Troubleshooting

### Common Issues

#### 1. AI Service Not Available
**Symptoms**: Yellow indicator, fallback service in use
**Solutions**:
- Check if Ollama is running: `curl http://localhost:11434/api/tags`
- Start Ollama: `ollama serve`
- Check model availability: `ollama list`

#### 2. Model Not Found
**Symptoms**: Error in AI service, fallback service active
**Solutions**:
- Install Llama 3: `ollama pull llama3`
- Check model name in configuration
- Verify model is available: `ollama list`

#### 3. Slow Response Times
**Symptoms**: Long delays in AI analysis
**Solutions**:
- Check Ollama performance
- Consider using a smaller model
- Increase timeout settings

#### 4. Memory Issues
**Symptoms**: Out of memory errors
**Solutions**:
- Reduce batch sizes
- Use smaller model
- Increase system memory

### Debug Mode
Enable debug logging by setting environment variable:
```bash
export AI_DEBUG=1
python app.py
```

## 🔒 Security

### API Security
- **Authentication Required**: All AI endpoints require admin authentication
- **Input Validation**: Comments are validated before processing
- **Error Handling**: Secure error messages without sensitive information

### Data Privacy
- **Local Processing**: All AI processing happens locally
- **No External Calls**: No data sent to external services
- **Secure Storage**: Comments stored securely in CSV files

## 📈 Performance

### Optimization Tips
1. **Batch Processing**: Process multiple comments together
2. **Caching**: Cache results for repeated analysis
3. **Model Selection**: Choose appropriate model size
4. **Resource Management**: Monitor memory and CPU usage

### Benchmarks
- **AI Service**: ~2-5 seconds per comment
- **Fallback Service**: ~0.1 seconds per comment
- **Memory Usage**: ~2-4GB for Llama 3
- **Concurrent Users**: Supports multiple simultaneous requests

## 🔄 Fallback Strategy

### Automatic Fallback
The system automatically falls back to rule-based analysis when:
- Ollama service is unavailable
- Model is not found
- API requests fail
- Timeout occurs

### Fallback Features
- **Rule-based Sentiment**: Keyword-based classification
- **Simple Summaries**: Truncated comment summaries
- **Basic Insights**: Statistical analysis only

## 🚀 Future Enhancements

### Planned Features
1. **Custom Models**: Support for custom fine-tuned models
2. **Batch Processing**: Efficient batch analysis
3. **Real-time Updates**: Live sentiment updates
4. **Advanced Analytics**: More sophisticated insights
5. **Multi-language Support**: Support for multiple languages

### Integration Options
1. **External APIs**: Integration with external AI services
2. **Database Storage**: Move from CSV to database
3. **Microservices**: Separate AI service deployment
4. **Cloud Deployment**: Cloud-based AI services

## 📞 Support

### Getting Help
1. **Check Logs**: Review application logs for errors
2. **Test AI Service**: Use the status API to check service health
3. **Verify Setup**: Run the setup script to verify installation
4. **Documentation**: Refer to this README for configuration

### Reporting Issues
When reporting issues, please include:
- Python version
- Ollama version and model
- Error messages and logs
- Steps to reproduce
- System specifications

---

**Built with ❤️ for the Ministry of Corporate Affairs eConsultation Platform**
