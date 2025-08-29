"""
Emoji mapping system with pretrained sentiment analysis model and keyword matching
"""

import json
import re
import os
from typing import List, Dict, Tuple
import numpy as np
from transformers import pipeline
import torch

class EmojiMapper:
    def __init__(self):
        # Load emoji database from JSON file
        self.load_emoji_database()
        
        # Initialize sentiment analysis model
        self.setup_sentiment_model()
        
        # Sentiment modifiers for contextual words
        self.sentiment_modifiers = {
            "very": 1.5, "really": 1.3, "super": 1.4, "extremely": 1.6,
            "totally": 1.3, "absolutely": 1.5, "not": -2.0, "never": -1.8,
            "barely": 0.3, "hardly": 0.4, "somewhat": 0.7, "quite": 1.2,
            "little": 0.5, "bit": 0.6, "kinda": 0.8, "sorta": 0.8,
            "so": 1.3, "too": 1.3
        }
        
        # Emoji sentiment mappings (for common emojis)
        self.emoji_sentiments = {
            # Very positive
            "😍": 0.95, "🥰": 0.9, "😘": 0.85, "🤩": 0.9, "😊": 0.8,
            "😄": 0.85, "😃": 0.8, "😀": 0.75, "🥳": 0.95, "🎉": 0.9,
            "❤️": 0.9, "💕": 0.85, "💖": 0.9, "✨": 0.7, "🌟": 0.75,
            "🎊": 0.85, "🎈": 0.7, "🌈": 0.75, "☀️": 0.7, "🌞": 0.7,
            
            # Positive
            "😎": 0.65, "🤗": 0.7, "😇": 0.65, "🙂": 0.5, "🤝": 0.6,
            "👍": 0.6, "👏": 0.7, "💪": 0.65, "✅": 0.6, "🎯": 0.6,
            "🚀": 0.65, "💡": 0.5, "🏆": 0.8, "🥇": 0.85, "⭐": 0.7,
            "🔥": 0.6, "💯": 0.75, "🙌": 0.7, "✊": 0.5, "👊": 0.4,
            
            # Neutral  
            "😐": 0, "😶": 0, "🤔": 0.05, "🧐": 0.05, "😏": 0.1,
            "🙄": -0.1, "😑": -0.05, "😴": 0, "🤷": 0, "💤": 0,
            "📚": 0, "💻": 0, "📱": 0, "⌚": 0, "🎮": 0.2,
            "🎵": 0.1, "🎶": 0.1, "📷": 0, "🎬": 0.1, "🎭": 0.1,
            
            # Negative
            "😢": -0.6, "😭": -0.8, "😔": -0.5, "😞": -0.55, "😟": -0.5,
            "😕": -0.4, "☹️": -0.5, "😣": -0.6, "😖": -0.65, "😫": -0.5,
            "😩": -0.5, "🥺": -0.3, "😤": -0.4, "😠": -0.7, "😡": -0.8,
            "🤬": -0.9, "💔": -0.85, "💀": -0.7, "☠️": -0.75, "⚠️": -0.3,
            
            # Very negative
            "🤮": -0.9, "🤢": -0.8, "😱": -0.7, "😨": -0.65, "😰": -0.6,
            "😥": -0.55, "🆘": -0.8, "❌": -0.5, "🚫": -0.5, "⛔": -0.6,
            
            # Fun/Playful
            "😂": 0.75, "🤣": 0.8, "😜": 0.5, "😝": 0.45, "🤪": 0.5,
            "😋": 0.55, "🤤": 0.4, "🙃": 0.3, "🤭": 0.4, "🤫": 0.2,
            "🤥": -0.3, "🤡": 0.3, "👻": 0.2, "👽": 0.2, "🤖": 0.1,
            "🦄": 0.5, "🦋": 0.5, "🌺": 0.5, "🌸": 0.5, "🌷": 0.5
        }
        
    def load_emoji_database(self):
        """Load emoji database from JSON file"""
        json_path = "emoji-en-US.json"
        
        if not os.path.exists(json_path):
            print(f"Warning: {json_path} not found. Using empty emoji database.")
            self.emoji_db = {}
            return
            
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                self.emoji_db = json.load(f)
            print(f"Loaded {len(self.emoji_db)} emojis from database")
        except Exception as e:
            print(f"Error loading emoji database: {e}")
            self.emoji_db = {}
    
    def setup_sentiment_model(self):
        """Initialize the pretrained sentiment analysis model"""
        try:
            # Use a lightweight model for sentiment analysis
            model_name = "distilbert-base-uncased-finetuned-sst-2-english"
            
            # Check if CUDA is available for faster inference
            device = 0 if torch.cuda.is_available() else -1
            
            # Create sentiment analysis pipeline
            self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model=model_name,
                device=device,
                max_length=512,
                truncation=True
            )
            
            print(f"Loaded sentiment model: {model_name}")
            
        except Exception as e:
            print(f"Error loading sentiment model: {e}")
            print("Falling back to keyword-only matching")
            self.sentiment_analyzer = None
    
    def get_text_sentiment(self, text: str) -> Tuple[str, float]:
        """
        Get sentiment of text using pretrained model
        Returns: (label, score) where label is 'POSITIVE' or 'NEGATIVE' and score is confidence
        """
        if not self.sentiment_analyzer or not text.strip():
            return ("NEUTRAL", 0.5)
        
        try:
            # Get sentiment prediction
            result = self.sentiment_analyzer(text[:512])[0]  # Limit text length
            label = result['label']
            score = result['score']
            
            # Convert to normalized sentiment score (-1 to 1)
            if label == 'POSITIVE':
                sentiment_score = score  # 0 to 1
            else:  # NEGATIVE
                sentiment_score = -score  # -1 to 0
            
            return (label, sentiment_score)
            
        except Exception as e:
            print(f"Error in sentiment analysis: {e}")
            return ("NEUTRAL", 0.0)
    
    def calculate_keyword_relevance(self, text: str, keywords: List[str]) -> float:
        """Calculate how relevant keywords are to the text"""
        text_lower = text.lower()
        words = text_lower.split()
        score = 0.0
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Skip emoticon-style keywords for now
            if keyword_lower.startswith(':') or keyword_lower.endswith(':'):
                continue
                
            # Check for exact word match (highest score)
            if keyword_lower in words:
                score += 3.0
            # Check for substring match (medium score)
            elif keyword_lower in text_lower:
                score += 1.5
            # Check for partial match (lowest score)
            elif any(keyword_lower in word or word in keyword_lower for word in words if len(word) > 2):
                score += 0.5
        
        return score
    
    def apply_modifiers(self, text: str, base_score: float) -> float:
        """Apply sentiment modifiers based on context words"""
        text_lower = text.lower()
        modified_score = base_score
        
        for modifier, multiplier in self.sentiment_modifiers.items():
            if modifier in text_lower:
                if multiplier < 0:
                    # Negative modifiers (like "not") reverse sentiment
                    modified_score *= multiplier
                else:
                    # Positive modifiers amplify sentiment
                    modified_score *= multiplier
        
        # Clamp to reasonable range
        return max(-2.0, min(2.0, modified_score))
    
    def analyze_text(self, text: str, num_suggestions: int = 5) -> List[Tuple[str, float]]:
        """Analyze text and return emoji suggestions with confidence scores"""
        if not text or not self.emoji_db:
            return []
        
        # Get sentiment from pretrained model
        sentiment_label, sentiment_score = self.get_text_sentiment(text)
        
        # Apply modifiers to sentiment
        adjusted_sentiment = self.apply_modifiers(text, sentiment_score)
        
        emoji_scores = {}
        
        # Score each emoji based on keywords and sentiment
        for emoji, keywords in self.emoji_db.items():
            if not keywords:
                continue
                
            # Calculate keyword relevance
            keyword_score = self.calculate_keyword_relevance(text, keywords)
            
            # Get emoji's inherent sentiment (if known)
            emoji_sentiment = self.emoji_sentiments.get(emoji, 0.0)
            
            # Calculate sentiment alignment
            sentiment_alignment = 0.0
            if emoji_sentiment != 0 and adjusted_sentiment != 0:
                # Both have sentiment - check if they align
                if (emoji_sentiment > 0 and adjusted_sentiment > 0) or \
                   (emoji_sentiment < 0 and adjusted_sentiment < 0):
                    # Same direction - positive alignment
                    sentiment_alignment = abs(emoji_sentiment * adjusted_sentiment) * 2
                else:
                    # Opposite direction - negative alignment
                    sentiment_alignment = -abs(emoji_sentiment * adjusted_sentiment)
            
            # Combine scores with weights
            total_score = (keyword_score * 1.0) + (sentiment_alignment * 0.8)
            
            # Boost score for strong keyword matches
            if keyword_score > 5:
                total_score *= 1.5
            
            if total_score > 0:
                emoji_scores[emoji] = total_score
        
        # Sort by score and get top suggestions
        sorted_emojis = sorted(emoji_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Normalize scores to confidence values (0-1)
        if sorted_emojis:
            max_score = sorted_emojis[0][1]
            if max_score > 0:
                sorted_emojis = [
                    (emoji, min(score/max_score, 1.0)) 
                    for emoji, score in sorted_emojis
                ]
        
        return sorted_emojis[:num_suggestions]
    
    def get_emoji_info(self, emoji: str) -> List[str]:
        """Get keywords/info about a specific emoji"""
        return self.emoji_db.get(emoji, [])
