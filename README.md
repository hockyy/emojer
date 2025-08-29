base# 🎯 Emojer - Smart Emoji Suggestion Widget for Windows

Emojer is an always-on-top Windows application that monitors your typing and suggests relevant emojis based on sentiment analysis and keyword matching. It analyzes your recent text in real-time and provides emoji suggestions that match the context and emotion of what you're writing.

## ✨ Features

- **Real-time Monitoring**: Analyzes your typing as you write across any application
- **Semantic Similarity Matching**: Uses word2vec embeddings to find emojis based on meaning, not just keywords
- **Analysis Display**: Shows exactly what text is being analyzed and how
- **Smart Spell Correction**: Lightweight spell checker fixes typos as you type (on space)
- **Colored Emojis**: Full-color emoji display using Windows emoji fonts
- **Windows Native Design**: Modern Windows-style interface with native controls
- **Pure Semantic Matching**: Uses advanced word embeddings to understand meaning and context
- **Always On Top**: Stays visible as a widget while you work
- **Customizable Analysis**: Choose between analyzing the last N words or the last sentence
- **Draggable Window**: Position the widget anywhere on your screen
- **Minimizable Interface**: Shrink to a compact view when not needed
- **Configurable Settings**: Adjust word count, suggestion count, and more
- **Direct Emoji Typing**: Click any emoji to type it directly + copy to clipboard
- **Clear Buffer (F11)**: Press F11 to clear typing history and start fresh
- **Privacy-Focused**: All processing happens locally on your machine

## 🚀 Installation

### Prerequisites
- Windows 10 or later
- Python 3.7 or higher

### Setup Steps

1. **Clone or download this repository** to your local machine

2. **Ensure you have the emoji database file**: `emoji-en-US.json` in the project directory

3. **Run the setup script** to install dependencies:
   ```batch
   setup.bat
   ```
   This will install all required Python packages and download the pretrained sentiment model.
   
   **Note**: First-time setup will download:
   - SentenceTransformer semantic model (~90MB)
   - Spell checker dictionary
   
   Total: ~90MB. This should take 1-2 minutes depending on your internet connection.

4. **Start the application**:
   ```batch
   emojer.bat
   ```
   Or run directly with Python:
   ```bash
   python emojer.py
   ```

## 🎮 How to Use

### Main Interface

- **Emoji Suggestions**: The main area shows emoji suggestions based on your recent typing
- **Confidence Indicator**: Hover over any emoji to see the confidence percentage
- **Copy Emoji**: Click on any emoji to copy it to your clipboard
- **Text Preview**: Shows the text being analyzed (truncated for privacy)

### Controls

- **⏸️/▶️ Toggle Monitoring**: Pause or resume text monitoring
- **➖ Minimize**: Shrink the widget to a compact header-only view
- **⚙️ Settings**: Open the settings dialog to customize behavior
- **Drag to Move**: Click and drag anywhere on the window to reposition it

### Settings

Access settings by clicking the ⚙️ button:

- **Number of words to analyze** (1-50): How many recent words to analyze
- **Analysis mode**:
  - *Words*: Analyze the last N words
  - *Sentence*: Analyze the last complete sentence
- **Number of suggestions** (1-10): How many emoji suggestions to show
- **Theme**: Choose between Light and Dark theme
- **Auto-copy**: Automatically copy selected emoji (experimental)

## 🧠 How It Works

Emojer uses pure semantic similarity for intelligent emoji matching:

1. **Semantic Vector Matching**: 
   - Pre-computes embeddings for all emoji keywords using SentenceTransformer
   - Converts your text into the same vector space
   - Finds emojis with highest cosine similarity to your text meaning

2. **Single AI Model**:
   - **SentenceTransformer (all-MiniLM-L6-v2)**: Pure semantic similarity matching
   - **Spell Checker**: Fast typo correction on space press

3. **Pure Similarity Scoring**:
   - 100% semantic similarity based on meaning
   - Cosine similarity between text and emoji embeddings
   - Fallback to keyword matching if needed

4. **Real-time Analysis Display**:
   - Shows raw typing buffer and processed text
   - Displays similarity scores and analysis method used
   - Confidence percentages for each emoji suggestion

5. **Colored Emoji Rendering**: Windows Segoe UI Emoji font for full-color display

The app combines:
- **Word2Vec-style Semantic Matching**: Pure meaning-based understanding
- **Mathematical Precision**: Direct cosine similarity scoring
- **Complete Transparency**: See raw buffer + processed text + similarity scores
- **Large Emoji Database**: 1900+ emojis with pre-computed embeddings
- **Native Windows UI**: Modern interface with detailed analysis panels

## 🔒 Privacy

- **Local Processing**: All text analysis happens locally on your computer
- **No Data Storage**: Text is only kept temporarily in memory (last 500 characters)
- **No Network Requests**: The app works completely offline
- **Pause Anytime**: You can pause monitoring at any time using the pause button

## 📊 Emoji Categories

The app includes a wide variety of emojis:
- 😊 Emotions and expressions
- 💪 Activities and gestures  
- 🎉 Celebrations and events
- 🍕 Food and drinks
- 💻 Objects and symbols
- 🐶 Animals and nature
- 🏆 Sports and achievements
- And many more!

## ⚙️ Customization

### Position
- Drag the window to any position on your screen
- Position is automatically saved and restored on restart

### Buffer Management
- The app keeps only the last 500 characters in memory
- Older text is automatically discarded for privacy and performance

### Performance
- Lightweight design with minimal CPU usage
- Suggestions update every 0.5 seconds to balance responsiveness and efficiency

## 🐛 Troubleshooting

### Application won't start
- Make sure Python 3.7+ is installed
- Run `setup.bat` to install dependencies
- Check that all required packages are installed: `pip list`

### No emoji suggestions appearing
- Make sure monitoring is enabled (▶️ button)
- Try typing more text (at least a few words)
- Check settings to ensure word count is appropriate

### Keyboard monitoring not working
- Some applications may block keyboard monitoring for security
- Try running the app as administrator
- Ensure no antivirus is blocking the app

### Performance issues
- Reduce the number of words to analyze in settings
- Minimize the widget when not actively using it
- Pause monitoring when not needed

## 📦 Dependencies

- `pynput`: Keyboard monitoring
- `sentence-transformers`: Semantic similarity embeddings (all-MiniLM-L6-v2)
- `transformers`: Required by sentence-transformers (but no direct usage)
- `torch`: Deep learning framework for running the semantic similarity model
- `scikit-learn`: Cosine similarity calculations
- `scipy`: Scientific computing utilities
- `numpy`: Numerical operations
- `pillow`: Image handling
- `pyperclip`: Clipboard operations
- `pyspellchecker`: Fast spell checking dictionary
- `emoji`: Emoji utilities
- `tkinter`: GUI framework with Windows native styling (included with Python)

## 🎯 Tips for Best Results

1. **Type naturally**: The app works best with normal conversational text
2. **Use complete words**: Partial words may not trigger suggestions
3. **Include context**: More context helps with better suggestions
4. **Experiment with settings**: Adjust word count and mode for your writing style
5. **Position strategically**: Place the widget where it won't obstruct your work

## 📝 License

This project is open source and available for personal and educational use.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add more emojis to the database
- Improve the sentiment analysis algorithm
- Enhance the UI/UX
- Fix bugs or improve performance

## 🎉 Enjoy Emojer!

Make your digital communication more expressive with smart emoji suggestions! 🚀
