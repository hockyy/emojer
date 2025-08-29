"""
Lightweight text processing with fast spell checking
"""

import re
import string
from typing import List, Optional
from spellchecker import SpellChecker

class TextProcessor:
    def __init__(self):
        # Initialize spell checker
        self.setup_spell_checker()
        
        # Common abbreviations that shouldn't be corrected
        self.keep_as_is = {
            'lol', 'lmao', 'rofl', 'omg', 'wtf', 'brb', 'btw', 'tbh', 
            'imo', 'imho', 'fyi', 'afaik', 'iirc', 'aka', 'asap', 'idk',
            'smh', 'nvm', 'ily', 'tbf', 'tfw', 'ftw', 'irl', 'jk',
            'dm', 'pm', 'rt', 'cc', 'fomo', 'yolo', 'bff', 'diy', 'etc',
            'ok', 'yeah', 'yep', 'nope', 'meh', 'hmm', 'ugh', 'wow'
        }
        
        # Manual corrections for common typos
        self.manual_corrections = {
            'teh': 'the', 'adn': 'and', 'taht': 'that', 'thsi': 'this',
            'waht': 'what', 'wnat': 'want', 'wiht': 'with', 'jsut': 'just',
            'htat': 'that', 'tehm': 'them', 'tehy': 'they', 'thier': 'their',
            'becuase': 'because', 'beacuse': 'because', 'recieve': 'receive',
            'beleive': 'believe', 'seperate': 'separate', 'definately': 'definitely',
            'occured': 'occurred', 'untill': 'until', 'wich': 'which',
            'alot': 'a lot', 'woudl': 'would', 'shoudl': 'should', 
            'coudl': 'could', 'dont': "don't", 'wont': "won't", 'cant': "can't",
            'im': "I'm", 'ive': "I've", 'youre': "you're", 'theyre': "they're",
            'thats': "that's", 'whats': "what's", 'heres': "here's",
            'theres': "there's", 'wheres': "where's", 'its': "it's",
            'ill': "I'll", 'well': "we'll", 'youll': "you'll",
            'isnt': "isn't", 'arent': "aren't", 'wasnt': "wasn't",
            'werent': "weren't", 'havent': "haven't", 'hasnt': "hasn't",
            'hadnt': "hadn't", 'wouldnt': "wouldn't", 'couldnt': "couldn't",
            'shouldnt': "shouldn't", 'didnt': "didn't", 'doesnt': "doesn't"
        }
    
    def setup_spell_checker(self):
        """Initialize lightweight spell checker"""
        try:
            self.spell = SpellChecker()
            print("Loaded spell checker")
        except Exception as e:
            print(f"Error loading spell checker: {e}")
            self.spell = None
    
    def should_correct(self, word: str) -> bool:
        """Check if word should be spell checked"""
        if not word or len(word) < 2:
            return False
        
        word_lower = word.lower()
        
        # Don't correct certain patterns
        if (word_lower in self.keep_as_is or
            word.startswith(('http', 'www', '@', '#')) or
            word.isdigit() or
            len(word) > 15):  # Very long words might be intentional
            return False
        
        return True
    
    def correct_word(self, word: str) -> str:
        """Correct a single word using spell checker"""
        if not self.should_correct(word):
            return word
        
        word_lower = word.lower()
        
        # Check manual corrections first (faster)
        if word_lower in self.manual_corrections:
            correction = self.manual_corrections[word_lower]
            # Preserve case
            if word.isupper():
                return correction.upper()
            elif word[0].isupper():
                return correction.capitalize()
            return correction
        
        # Use spell checker for other words
        if self.spell and word_lower not in self.spell:
            # Get correction candidates
            candidates = self.spell.candidates(word_lower)
            if candidates:
                # Get the most likely correction
                best_correction = min(candidates, key=lambda x: self.spell.edit_distance_2(word_lower, x))
                
                # Only correct if the edit distance is small (avoid over-correction)
                if len(word) >= 4 and len(best_correction) >= 4:
                    # Preserve case
                    if word.isupper():
                        return best_correction.upper()
                    elif word[0].isupper():
                        return best_correction.capitalize()
                    return best_correction
        
        return word
    
    def process_new_word(self, text_buffer: List[str]) -> List[str]:
        """
        Process buffer when space is pressed to correct the last word
        """
        if not text_buffer:
            return text_buffer
        
        # Get current text
        text = ''.join(text_buffer)
        
        # Find words
        words = re.findall(r'\b\w+\b', text)
        if len(words) < 1:
            return text_buffer
        
        # Get the last complete word (before the space we just typed)
        if text.endswith(' ') and len(words) >= 1:
            last_word = words[-1]
            corrected_word = self.correct_word(last_word)
            
            if corrected_word != last_word:
                # Replace in buffer
                text_str = ''.join(text_buffer)
                # Find last occurrence of the word
                last_pos = text_str.rfind(last_word)
                if last_pos != -1:
                    new_text = text_str[:last_pos] + corrected_word + text_str[last_pos + len(last_word):]
                    return list(new_text)
        
        return text_buffer
    
    def clean_text(self, text: str) -> str:
        """Clean text by removing excessive whitespace"""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        # Strip
        return text.strip()
    
    def extract_clean_words(self, text: str, last_n: int = 10) -> str:
        """Extract and return the last N words"""
        text = self.clean_text(text)
        words = text.split()
        if len(words) > last_n:
            words = words[-last_n:]
        return ' '.join(words)
    
    def extract_last_sentence(self, text: str) -> str:
        """Extract the last sentence"""
        text = self.clean_text(text)
        sentences = re.split(r'[.!?]+', text)
        for sentence in reversed(sentences):
            sentence = sentence.strip()
            if sentence:
                return sentence
        return text