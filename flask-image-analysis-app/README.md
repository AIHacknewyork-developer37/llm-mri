# Flask Image Analysis App

This is a Flask web application that allows users to upload images and displays the analysis results on the screen. The application is structured to facilitate easy development and testing.

## Project Structure

```
flask-image-analysis-app
├── src
│   ├── app.py                # Entry point of the Flask application
│   ├── routes.py             # Defines application routes
│   ├── model.py              # Contains image analysis logic
│   ├── utils.py              # Utility functions for the application
│   ├── templates
│   │   ├── index.html        # HTML template for image upload
│   │   └── result.html       # HTML template for displaying results
│   └── static
│       ├── css
│       │   └── styles.css    # CSS styles for the application
│       └── js
│           └── main.js       # JavaScript for client-side functionality
├── uploads                    # Directory for temporarily storing uploaded images
├── tests
│   └── test_app.py           # Unit tests for the application
├── requirements.txt           # Lists project dependencies
├── config.py                 # Configuration settings for the Flask app
├── Dockerfile                 # Docker image specifications
├── .gitignore                 # Files and directories to ignore in Git
└── README.md                  # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone <repository-url>
   cd flask-image-analysis-app
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```
   python src/app.py
   ```

5. **Access the application:**
   Open your web browser and go to `http://127.0.0.1:5000`.

## Usage

- Navigate to the upload page to select and upload an image.
- After uploading, the application will process the image and display the analysis results on a new page.

## Testing

To run the tests, ensure your virtual environment is activated and execute:
```
pytest tests/test_app.py
```

## Docker

To build and run the application using Docker, use the following commands:
```
docker build -t flask-image-analysis-app .
docker run -p 5000:5000 flask-image-analysis-app
```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Azure OpenAI / Model integration

This app can call an Azure OpenAI deployment to analyze images. Set the following environment variables before running the app (or create a `.env` file in the project root for local development):

```
AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=your_deployment_name
```

The sample model the user provided has deployment name `gpt-4.1` at an Azure endpoint.

Install the Semantic Kernel SDK before running the app if you haven't already:
```powershell
pip install -r requirements.txt
```

For security, do not commit `.env` to version control.