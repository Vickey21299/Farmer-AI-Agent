# AI Agent for Farmers 🌾

An intelligent voice-based assistant that helps Indian farmers with weather updates, market prices, financial advice, and agricultural guidance in their local languages.

## Features 🌟

### 1. Weather and Climate Tool 🌦️
- Real-time weather updates
- Temperature and humidity information
- Rainfall predictions
- Local weather forecasts

### 2. Agricultural Market Price Tool 💰
- Current crop prices
- Market trends
- Price comparisons across mandis
- Daily rate updates

### 3. Financial and Government Scheme Advisor 🏦
- Information about government schemes
- Loan assistance
- Banking guidance
- Insurance information

### 4. Pest and Crop Disease Advisor 🌿
- Disease identification
- Treatment recommendations
- Preventive measures
- Crop protection guidance

## Installation 🛠️

1. Clone the repository:
```bash
git clone https://github.com/yourusername/farmer-ai-agent.git
cd farmer-ai-agent
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

## Required API Keys 🔑

Create accounts and obtain API keys for:
- ElevenLabs (Speech synthesis)
- Google Gemini (AI model)
- Twilio (Voice calls)
- Weather API (OpenWeatherMap/AccuWeather)

## Usage 📱

1. Start the server:
```bash
python main.py
```

2. Make a voice call to the system:
```bash
curl -X POST http://localhost:5000/call-and-process \
     -H "Content-Type: application/json" \
     -d '{"number": "+91XXXXXXXXXX"}'
```

## Supported Languages 🗣️

- Hindi (hi-IN)
- English (en-US)
- Tamil (ta-IN)
- Gujarati (gu-IN)

## Project Structure 📁

```
farmer-ai-agent/
├── main.py           # Main application entry point
├── services/         # Core services
│   ├── nlu.py       # Natural Language Understanding
│   ├── tts.py       # Text-to-Speech
│   ├── stt.py       # Speech-to-Text
│   └── gemini_response.py # AI Response Generation
├── requirements.txt  # Project dependencies
└── .env             # Environment variables
```

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to the branch
5. Open a Pull Request

## License 📄

MIT License - See LICENSE file for details

## Acknowledgments 🙏

- ElevenLabs for Speech Synthesis
- Google Gemini for AI capabilities
- Twilio for Voice Integration
