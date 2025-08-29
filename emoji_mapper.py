"""
Emoji mapping system with semantic similarity using sentence embeddings
"""

import json
import os
from typing import List, Dict, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class EmojiMapper:
    def __init__(self):
        # Load emoji database from JSON file
        self.load_emoji_database()
        
        # Initialize similarity model
        self.setup_similarity_model()
        
        # Pre-compute emoji embeddings
        self.compute_emoji_embeddings()
        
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
    
    def setup_similarity_model(self):
        """Initialize sentence transformer for semantic similarity"""
        try:
            # Use a lightweight but effective model
            model_name = "all-MiniLM-L6-v2"
            
            self.similarity_model = SentenceTransformer(model_name)
            print(f"Loaded similarity model: {model_name}")
            
        except Exception as e:
            print(f"Error loading similarity model: {e}")
            print("Semantic matching will be disabled")
            self.similarity_model = None
    

    
    def compute_emoji_embeddings(self):
        """Pre-compute embeddings for all emoji keywords"""
        if not self.similarity_model:
            return
        
        print("Computing emoji embeddings...")
        self.emoji_embeddings = {}
        
        for emoji, keywords in self.emoji_db.items():
            if not keywords:
                continue
            
            # Combine keywords into a single text for embedding
            # Filter out emoticon-style keywords and join meaningful ones
            meaningful_keywords = [
                kw for kw in keywords 
                if not kw.startswith(':') and not kw.endswith(':') 
                and len(kw) > 1 and kw.replace('_', ' ').isalpha()
            ]
            
            if meaningful_keywords:
                # Create a descriptive text from keywords
                combined_text = ' '.join(meaningful_keywords[:10])  # Limit to first 10 keywords
                combined_text = combined_text.replace('_', ' ')  # Replace underscores with spaces
                
                try:
                    # Generate embedding
                    embedding = self.similarity_model.encode(combined_text, convert_to_tensor=False)
                    self.emoji_embeddings[emoji] = embedding
                except Exception as e:
                    print(f"Error computing embedding for {emoji}: {e}")
        
        print(f"Computed embeddings for {len(self.emoji_embeddings)} emojis")
    

    
    def analyze_text(self, text: str, num_suggestions: int = 5) -> Tuple[List[Tuple[str, float]], str]:
        """
        Analyze text and return emoji suggestions with confidence scores based purely on semantic similarity
        Returns: (suggestions, analysis_info)
        """
        if not text or not self.emoji_db:
            return [], "No text to analyze"
        
        # Clean the text
        clean_text = text.strip()
        
        # Prepare analysis info
        analysis_info = f"Text: '{clean_text}' | Method: "
        
        emoji_scores = {}
        
        # Use semantic similarity if model is available
        if self.similarity_model and self.emoji_embeddings:
            try:
                # Get embedding for input text
                text_embedding = self.similarity_model.encode(clean_text, convert_to_tensor=False)
                text_embedding = text_embedding.reshape(1, -1)
                
                # Calculate similarities with all emoji embeddings
                for emoji, emoji_embedding in self.emoji_embeddings.items():
                    emoji_embedding = emoji_embedding.reshape(1, -1)
                    
                    # Calculate cosine similarity (pure semantic matching)
                    similarity = cosine_similarity(text_embedding, emoji_embedding)[0][0]
                    
                    # Use similarity directly as score
                    if similarity > 0.1:  # Threshold to filter out very low matches
                        emoji_scores[emoji] = similarity
                
                analysis_info += "Semantic similarity"
                        
            except Exception as e:
                print(f"Error in semantic analysis: {e}")
                analysis_info += f"Semantic similarity (Error: {str(e)[:30]})"
        
        # Fallback to keyword matching if semantic fails or no results
        if not emoji_scores:
            analysis_info += "Keyword matching (fallback)"
            for emoji, keywords in self.emoji_db.items():
                if not keywords:
                    continue
                    
                score = self.calculate_keyword_relevance(clean_text.lower(), keywords)
                if score > 0:
                    emoji_scores[emoji] = score / 10.0  # Normalize keyword scores
        
        # Sort by score and return top suggestions
        sorted_emojis = sorted(emoji_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Normalize scores to confidence values (0-1)
        if sorted_emojis:
            max_score = sorted_emojis[0][1]
            if max_score > 0:
                sorted_emojis = [
                    (emoji, min(score/max_score, 1.0)) 
                    for emoji, score in sorted_emojis
                ]
        
        # Add similarity score info to analysis
        if sorted_emojis:
            top_score = sorted_emojis[0][1]
            analysis_info += f" | Top match: {top_score:.3f} similarity"
        
        return sorted_emojis[:num_suggestions], analysis_info
    
    def calculate_keyword_relevance(self, text: str, keywords: List[str]) -> float:
        """Fallback keyword matching method"""
        words = text.split()
        score = 0.0
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Skip emoticon-style keywords
            if keyword_lower.startswith(':') or keyword_lower.endswith(':'):
                continue
                
            # Check for matches
            if keyword_lower in words:
                score += 2.0
            elif keyword_lower in text:
                score += 1.0
            elif any(keyword_lower in word or word in keyword_lower for word in words if len(word) > 2):
                score += 0.5
        
        return score
    
    def get_emoji_info(self, emoji: str) -> List[str]:
        """Get keywords/info about a specific emoji"""
        return self.emoji_db.get(emoji, [])