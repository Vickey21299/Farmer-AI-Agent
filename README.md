# AI Agent for Farmers 🌾

An intelligent, voice-based assistant that helps Indian farmers with weather updates, market prices, financial advice, and agricultural guidance in their local languages.

## Motivation 🙏

The motivation for this project stems from a desire to bridge the information gap in rural Indian agriculture. While smartphones and internet access are becoming more common, many farmers still face barriers to using apps or websites due to low literacy or a lack of technical skills. The most reliable and accessible technology they have is the basic feature phone, which is primarily used for voice calls.

This project uses **AI to transform the simple phone call into a powerful tool** for knowledge dissemination. By leveraging a voice-based interface, the assistant empowers farmers to access critical, real-time information in a natural, conversational way. This helps them make more informed decisions about their crops, finances, and resources, ultimately leading to improved productivity and income.

## Features 🌟

* **Weather and Climate Tool 🌦️**: Get real-time weather updates, temperature, humidity, and rainfall predictions for specific locations.
* **Agricultural Market Price Tool 💰**: Access current crop prices, market trends, and price comparisons to ensure a fair selling price.
* **Financial and Government Scheme Advisor 🏦**: Receive clear information about government schemes, loan assistance, and banking guidance tailored to their needs.
* **Pest and Crop Disease Advisor 🌿**: Identify common crop diseases and pests, and get advice on treatment and preventive measures.

## Installation 🛠️

1. Clone the repository:
```bash
git clone https://github.com/Vickey21299/Farmer-AI-Agent.git
```

2. Navigate to the project directory and create a virtual environment:
```bash
cd Farmer-AI-Agent
python -m venv venv
```

3. Activate the virtual environment:
```bash
# On Windows
.\venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

4. Install the project dependencies:
```bash
pip install -r requirements.txt
```

5. Set up environment variables:
```bash
cp .env.example .env
```

## Required API Keys 🔑

This project relies on several key APIs to function:
* **Twilio**: For handling phone calls and webhook-based conversational flow
* **Google Gemini**: The LLM that generates intelligent responses
* **OpenWeatherMap**: For retrieving real-time weather data
* **ElevenLabs**: For high-quality text-to-speech conversion

## Usage 📱

1. Start the FastAPI server:
```bash
python main.py
```

2. The server will display your local URL and Ngrok public URL. Use the `/docs` endpoint for API documentation.

3. Make a call using curl:
```bash
curl -X POST http://localhost:5000/make_call \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "to_number=+91XXXXXXXXXX"
```

## Supported Languages 🗣️

* Hindi (hi-IN)
* English (en-US)
* Tamil (ta-IN)
* Gujarati (gu-IN)

## Project Structure 📁

```
farmer-ai-agent/
├── main.py           # Main FastAPI application
├── services/         # Core backend services
│   ├── gemini_response.py # AI response generation and RAG logic
│   ├── nlu.py       # Natural Language Understanding (NLU)
│   ├── geocoding.py   # API for converting city names to coordinates
│   ├── weather.py     # API for fetching weather data
│   └── twilio_service.py # Twilio API integration
├── requirements.txt  # Project dependencies
└── .env             # Environment variables
```

## Contributing 🤝

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature-name`)
3. Commit changes (`git commit -m 'feat: Add new feature'`)
4. Push to branch (`git push origin feature/your-feature-name`)
5. Open a Pull Request

## License 📄

MIT License - See LICENSE file for details

## Acknowledgments 🙏

* Twilio for voice integration
* Google Gemini for AI capabilities
* ElevenLabs for advanced speech synthesis
* OpenWeatherMap for providing weather data
- Google Gemini for AI capabilities
- Twilio for Voice Integration
