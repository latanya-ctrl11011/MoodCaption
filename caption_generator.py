import os
from PIL import Image
from transformers import pipeline
import random
import json
import nltk
from nltk.corpus import wordnet
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag

# Download necessary NLTK data
nltk.download('wordnet', quiet=True)
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)

class generate_caption:
    def __init__(self):
        # Initialize image captioning model
        print("Loading image captioning model...")
        self.caption_generator = pipeline("image-to-text", model="Salesforce/blip-image-captioning-base")
        
        # Initialize sentiment analysis
        print("Loading sentiment analysis model...")
        self.sentiment_analyzer = pipeline("sentiment-analysis")
        
        # Define mood templates with song references
        self.mood_templates = {
            "happy": [
                "Radiating joy in every pixel! 🌟 {} | This moment perfectly matches the song vibes ✨",
                "Happiness captured! {} #GoodVibes | Currently on repeat: this amazing track 🎵",
                "Living my best life! {} ✨ | Music makes everything better 🎧"
            ],
            "sad": [
                "Finding beauty in the quiet moments. {} | Music playing softly in the background 🎶",
                "Some days are for reflection... {} | This song says it all 💭",
                "Embracing all emotions. {} #Authentic | The perfect soundtrack for today 🖤"
            ],
            "energetic": [
                "Can't stop the energy! {} #FullPower | Dancing all day long 💃",
                "Chasing thrills and making memories! {} | Music fueling today's adventures 🔥",
                "Electric moments! {} ⚡ | Turn the volume up to maximum! 🎵"
            ],
            "calm": [
                "Finding peace in the moment. {} | The perfect soundtrack for this tranquility ✨",
                "Tranquility captured. {} #InnerPeace | Meditating to the perfect melody today 🧘‍♀️",
                "Quiet moments, loud thoughts. {} | Music speaks to my soul right now 💭"
            ],
            "romantic": [
                "Heart full of love. {} ❤️ | Music playing in the background of this perfect moment",
                "Some moments feel like magic. {} | This is our song 💫",
                "Love in every detail. {} #HeartFull | This melody puts my feelings into words 💕"
            ]
        }
        
        # Social media caption templates
        self.social_media_templates = {
            "happy": [
                "When your favorite song comes on and suddenly everything is perfect ✨ {}",
                "POV: The perfect track starts playing and {} #GoodVibes",
                "That feeling when the music matches your mood perfectly! {} 🎵"
            ],
            "sad": [
                "This song on repeat because some feelings can't be put into words. {}",
                "Letting the music say what I can't. {} #DeepFeelings",
                "Some songs just understand. {} | Now playing my feelings 🎧"
            ],
            "energetic": [
                "Main character energy when this beat drops! {} 💯",
                "POV: Your anthem comes on and suddenly you're unstoppable. {} ⚡",
                "This song = instant mood boost! {} | On repeat all day 🔥"
            ],
            "calm": [
                "Finding my center with this melody today. {} #PeaceOfMind",
                "The perfect pairing: This moment + this song 🍃 {}",
                "Music has been my meditation today. {} #Mindfulness"
            ],
            "romantic": [
                "When the song hits different because you're thinking of someone special. {} ❤️",
                "This song + this moment = everything. {} #HeartFull",
                "That melody that makes you feel everything at once. {} 💫"
            ]
        }
        
        # Simplified mood words for song analysis (without audio processing)
        self.mood_words = {
            "happy": ["happy", "joy", "cheerful", "fun", "upbeat", "bright", "sunny"],
            "sad": ["sad", "melancholy", "blue", "down", "somber", "heavy", "tearful"],
            "energetic": ["energetic", "fast", "upbeat", "powerful", "strong", "dynamic"],
            "calm": ["calm", "peaceful", "relaxed", "gentle", "soothing", "tranquil"],
            "romantic": ["romantic", "love", "tender", "sweet", "passionate", "intimate"]
        }
        
        # Add trending hashtags by mood
        self.trending_hashtags = {
            "happy": ["#GoodVibes", "#HappyMoments", "#Blessed", "#PositiveEnergy", "#GoodMood"],
            "sad": ["#DeepThoughts", "#InMyFeelings", "#Reflection", "#EmotionalIntelligence", "#SoulSearching"],
            "energetic": ["#FullPower", "#NoLimits", "#PositiveVibes", "#HighEnergy", "#PowerMode"],
            "calm": ["#InnerPeace", "#Tranquility", "#MindfulMoments", "#Serenity", "#CalmMind"],
            "romantic": ["#LoveLanguage", "#HeartFull", "#SoulConnection", "#LoveVibes", "#RomanticMood"]
        }
        
        # Music-related hashtags
        self.music_hashtags = ["#NowPlaying", "#CurrentlyListening", "#SongOfTheDay", "#MusicMood", "#Soundtrack", "#GoodMusic"]
    
    def analyze_image(self, image_path):
        """Generate caption from image"""
        try:
            image = Image.open(image_path).convert('RGB')
            result = self.caption_generator(image)
            
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', "A beautiful image")
            return "A beautiful image"
        except Exception as e:
            print(f"Error analyzing image: {e}")
            return "A beautiful image"
    
    def analyze_song_name(self, song_name):
        """Analyze song mood based on name"""
        song_name = song_name.lower()
        
        # Count mood words in song name
        mood_scores = {mood: 0 for mood in self.mood_words}
        
        for mood, words in self.mood_words.items():
            for word in words:
                if word in song_name:
                    mood_scores[mood] += 1
        
        # Find the highest scoring mood
        max_score = max(mood_scores.values())
        if max_score > 0:
            # Get all moods with the maximum score
            top_moods = [mood for mood, score in mood_scores.items() if score == max_score]
            return random.choice(top_moods)
        else:
            # Default to a random mood if no keywords match
            return random.choice(list(self.mood_words.keys()))
    
    def enhance_caption(self, caption, mood):
        """Enhance caption using NLP techniques"""
        try:
            # Tokenize and POS tag the caption
            tokens = word_tokenize(caption)
            tagged = pos_tag(tokens)
            
            # Extract adjectives
            adjectives = [word for word, tag in tagged if tag.startswith('JJ')]
            
            # Check sentiment alignment
            sentiment_result = self.sentiment_analyzer(caption)
            caption_sentiment = "positive" if sentiment_result[0]["label"] == "POSITIVE" else "negative"
            mood_sentiment = "positive" if mood in ["happy", "energetic", "romantic"] else "negative"
            
            # Enhance caption
            enhanced_caption = caption
            
            # Replace adjectives based on mood if we find any
            if adjectives and random.random() > 0.5:
                adj_to_replace = random.choice(adjectives)
                
                # Get synonyms
                synonyms = []
                for syn in wordnet.synsets(adj_to_replace, pos=wordnet.ADJ):
                    for lemma in syn.lemmas():
                        synonyms.append(lemma.name())
                
                if synonyms:
                    new_adj = random.choice(synonyms).replace("_", " ")
                    enhanced_caption = enhanced_caption.replace(adj_to_replace, new_adj)
            
            # Add mood-specific embellishment if sentiment doesn't match
            if caption_sentiment != mood_sentiment:
                mood_phrases = {
                    "happy": ["joyfully", "with happiness", "cheerfully"],
                    "sad": ["thoughtfully", "reflectively", "soulfully"],
                    "energetic": ["energetically", "actively", "vibrantly"],
                    "calm": ["peacefully", "serenely", "tranquilly"],
                    "romantic": ["lovingly", "tenderly", "affectionately"]
                }
                
                if mood in mood_phrases:
                    if enhanced_caption.endswith("."):
                        enhanced_caption = enhanced_caption[:-1]
                    enhanced_caption += f" {random.choice(mood_phrases[mood])}."
            
            return enhanced_caption
        except Exception as e:
            print(f"Error enhancing caption: {e}")
            return caption
    
    def create_social_caption(self, caption, song_name, mood):
        """Create social media style caption with song reference"""
        try:
            # Select a template from social media templates
            if random.random() > 0.3 and mood in self.social_media_templates:
                template = random.choice(self.social_media_templates[mood])
                social_caption = template.format(caption)
            else:
                # Use regular mood templates but with song reference
                template = random.choice(self.mood_templates[mood])
                social_caption = template.format(caption)
            
            # Add song name if not already present
            if song_name.lower() not in social_caption.lower():
                social_caption += f" | '{song_name}' 🎵"
            
            # Add hashtags
            hashtags = []
            
            # Add 1-2 mood hashtags
            if mood in self.trending_hashtags:
                hashtags.extend(random.sample(self.trending_hashtags[mood], k=min(2, len(self.trending_hashtags[mood]))))
            
            # Add 1 music hashtag
            hashtags.append(random.choice(self.music_hashtags))
            
            # Create song-specific hashtag (remove spaces and special characters)
            song_hashtag = "#" + "".join(c for c in song_name if c.isalnum())
            hashtags.append(song_hashtag)
            
            # Add hashtags to caption
            social_caption += "\n\n" + " ".join(hashtags)
            
            return social_caption
        except Exception as e:
            print(f"Error creating social caption: {e}")
            return caption + f" | '{song_name}' vibes ✨ #GoodMusic"
    
    def generate_captions(self, image_path, song_name):
        """Generate captions based on image and song name"""
        try:
            print("Analyzing image...")
            raw_caption = self.analyze_image(image_path)
            
            print("Analyzing song mood...")
            song_mood = self.analyze_song_name(song_name)
            
            print("Enhancing caption...")
            enhanced_caption = self.enhance_caption(raw_caption, song_mood)
            
            # Generate captions based on mood templates
            captions = []
            
            # Create social media caption
            social_caption = self.create_social_caption(enhanced_caption, song_name, song_mood)
            captions.append(social_caption)
            
            # Add enhanced caption with song reference
            song_enhanced_caption = f"{enhanced_caption} | Listening to '{song_name}' {random.choice(['right now', 'on repeat', 'as I post this', 'today'])} 🎵"
            captions.append(song_enhanced_caption)
            
            # Add template-based captions
            for template in self.mood_templates[song_mood]:
                caption_text = template.format(enhanced_caption if random.random() > 0.5 else raw_caption)
                # Add song name if not in template
                if song_name.lower() not in caption_text.lower():
                    caption_text = caption_text.replace("the song", f"'{song_name}'")
                    caption_text = caption_text.replace("this song", f"'{song_name}'")
                captions.append(caption_text)
            
            # Add some social media templates
            if song_mood in self.social_media_templates:
                for template in random.sample(self.social_media_templates[song_mood], k=min(2, len(self.social_media_templates[song_mood]))):
                    caption_text = template.format(enhanced_caption if random.random() > 0.5 else raw_caption)
                    # Add song name if not already present
                    if song_name.lower() not in caption_text.lower():
                        caption_text += f" | '{song_name}' 🎵"
                    captions.append(caption_text)
            
            return captions, song_mood, raw_caption, enhanced_caption
        except Exception as e:
            print(f"Error generating caption: {e}")
            # Return fallback values
            fallback_caption = f"A beautiful moment with '{song_name}' playing in the background ✨ #GoodVibes"
            return [fallback_caption], "happy", "A beautiful image", "A beautiful image"

# Demo function
def main():
    print("Initializing Caption Generator...")
    generator = generate_caption()
    
    # Example usage
    image_path = input("\nEnter path to your image: ")
    
    if not os.path.exists(image_path):
        print("Error: Image file does not exist.")
        return
    
    # Instead of audio file, ask for song name
    song_name = input("Enter the name of the song that matches the image mood: ")
    
    print("\nGenerating captions...\n")
    captions, mood, raw_caption, enhanced_caption = generator.generate_captions(image_path, song_name)
    
    print("\n===== Results =====")
    print(f"Raw Image Caption: {raw_caption}")
    print(f"NLP-Enhanced Caption: {enhanced_caption}")
    print(f"Detected Song Mood: {mood}")
    print("\nGenerated Social Media Captions:")
    for i, caption in enumerate(captions, 1):
        print(f"{i}. {caption}")

if __name__ == "__main__":
    main()